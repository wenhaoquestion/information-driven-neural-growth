/* Bound all Python-domain allocations, including interpreter initialization.
   Build on Darwin against the same non-debug CPython used for the run:
   cc -std=c11 -O2 $(python3-config --includes) resource_pool.c -o resource_pool $(python3-config --embed --ldflags)
   A bounded Python heap does not bound non-Python mappings. Refuse science
   when the separate native task footprint gate is unavailable. */
#include <Python.h>
#include <mach/mach.h>
#include <malloc/malloc.h>
#include <pthread.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/resource.h>
#include <unistd.h>

enum { WORKER_MIB = 96, STACK_MIB = 8, POOL_MIB = 24, MIB = 1024 * 1024 };
typedef union Header Header;
union Header {
    max_align_t alignment;
    Header *next;
    unsigned order;
};
static union { max_align_t alignment; unsigned char bytes[POOL_MIB * MIB]; } heap;
static size_t used;
static Header *free_blocks[32];
static pthread_mutex_t pool_lock = PTHREAD_MUTEX_INITIALIZER;
static PyMemAllocatorEx previous[3];
static kern_return_t task_result;

static void fail(void)
{
    static const char why[] = "R31 bounded CPython pool rejected allocation\n";
    (void)write(STDERR_FILENO, why, sizeof(why) - 1);
    _exit(75);
}

static int in_pool(void *ptr)
{
    uintptr_t here = (uintptr_t)ptr, start = (uintptr_t)heap.bytes;
    return here >= start && here - start < sizeof(heap.bytes);
}

static void *pool_malloc(void *ctx, size_t n)
{
    (void)ctx;
    if (n == 0) n = 1;
    if (n > sizeof(heap.bytes) - sizeof(Header)) fail();
    size_t size = 1;
    unsigned order = 0;
    while (size < n + sizeof(Header)) { size *= 2; ++order; }

    pthread_mutex_lock(&pool_lock);
    Header *head = free_blocks[order];
    if (head) {
        free_blocks[order] = head->next;
    } else {
        if (size > sizeof(heap.bytes) - used) fail();
        head = (Header *)(heap.bytes + used);
        used += size;
    }
    head->order = order;
    pthread_mutex_unlock(&pool_lock);
    return head + 1;
}

static void pool_free(void *ctx, void *ptr)
{
    if (ptr == NULL) return;
    if (!in_pool(ptr)) {
        PyMemAllocatorEx *prior = ctx;
        prior->free(prior->ctx, ptr);
        return;
    }
    Header *head = (Header *)ptr - 1;
    pthread_mutex_lock(&pool_lock);
    unsigned order = head->order;
    head->next = free_blocks[order];
    free_blocks[order] = head;
    pthread_mutex_unlock(&pool_lock);
}

static void *pool_calloc(void *ctx, size_t count, size_t width)
{
    if (count && width > SIZE_MAX / count) fail();
    size_t n = count * width;
    void *out = pool_malloc(ctx, n);
    memset(out, 0, n);
    return out;
}

static void *pool_realloc(void *ctx, void *old, size_t n)
{
    if (!old) return pool_malloc(ctx, n);
    size_t old_size;
    if (in_pool(old)) {
        Header *head = (Header *)old - 1;
        old_size = ((size_t)1 << head->order) - sizeof(Header);
        if (n <= old_size) return old;
    } else {
        /* The explicit preconfiguration selects malloc before any hooks. */
        old_size = malloc_size(old);
        if (!old_size) fail();
    }
    void *out = pool_malloc(ctx, n);
    memcpy(out, old, old_size < n ? old_size : n);
    pool_free(ctx, old);
    return out;
}

static PyObject *get_caps(PyObject *self, PyObject *unused)
{
    (void)self; (void)unused;
    return Py_BuildValue("(iiin)", (int)task_result, WORKER_MIB, POOL_MIB, (Py_ssize_t)used);
}
static PyMethodDef methods[] = {
    {"get_caps", get_caps, METH_NOARGS, "Native result, worker MiB, pool MiB, pool high water."},
    {NULL, NULL, 0, NULL}
};
static struct PyModuleDef module = {
    PyModuleDef_HEAD_INIT, "_r31_caps", NULL, -1, methods
};
static PyObject *init_caps(void) { return PyModule_Create(&module); }

static void check(PyStatus status)
{
    if (PyStatus_Exception(status)) Py_ExitStatusException(status);
}

int main(int argc, char **argv)
{
    if (argc < 4) {
        fputs("usage: resource_pool PYTHON /path/resource_worker.py --probe|SCRIPT [ARGS...]\n", stderr);
        return 64;
    }
    const char *leaf = strrchr(argv[2], '/');
    if (strcmp(leaf ? leaf + 1 : argv[2], "resource_worker.py")) return 64;
    const int probe = argc == 4 && strcmp(argv[3], "--probe") == 0;
    int previous_limit = 0;
    task_result = task_set_phys_footprint_limit(mach_task_self(), WORKER_MIB, &previous_limit);
    fprintf(stderr, "r31_native footprint_kr=%d requested_mib=%d pool_mib=%d\n",
            task_result, WORKER_MIB, POOL_MIB);
    if (task_result != KERN_SUCCESS && !probe) return 78;
    struct rlimit stack = {STACK_MIB * MIB, STACK_MIB * MIB};
    if (setrlimit(RLIMIT_STACK, &stack) != 0) { perror("stack limit"); return 78; }

    PyPreConfig pre;
    PyPreConfig_InitIsolatedConfig(&pre);
    pre.allocator = PYMEM_ALLOCATOR_MALLOC;
    check(Py_PreInitialize(&pre));
    if (PyImport_AppendInittab("_r31_caps", init_caps) == -1) return 78;
    for (int i = PYMEM_DOMAIN_RAW; i <= PYMEM_DOMAIN_OBJ; ++i) {
        PyMem_GetAllocator(i, &previous[i]);
        PyMemAllocatorEx limited = {
            &previous[i], pool_malloc, pool_calloc, pool_realloc, pool_free
        };
        PyMem_SetAllocator(i, &limited);
    }
#ifdef Py_DEBUG
#error Use a non-debug CPython build with the explicit malloc preconfiguration.
#endif
    PyConfig config;
    PyConfig_InitIsolatedConfig(&config);
    config.parse_argv = 1;
    config.site_import = 0;
    config.write_bytecode = 0;
    check(PyConfig_SetBytesString(&config, &config.program_name, argv[1]));
    check(PyConfig_SetBytesArgv(&config, argc - 1, argv + 1));
    check(Py_InitializeFromConfig(&config));
    PyConfig_Clear(&config);
    return Py_RunMain();
}
