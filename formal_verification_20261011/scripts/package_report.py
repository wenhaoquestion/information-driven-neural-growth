"""Bind final delivery documentation to current proof, registry and PDF evidence."""
from pathlib import Path
import collections, datetime, hashlib, json, re

root=Path(__file__).resolve().parents[1]
def read(p): return json.loads((root/p).read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
registry=read('audit/claim_registry.json')
verified=read('technical/verified_declarations.json')
replay=read('technical/kernel_replay.json')
paper=read('paper_support/final_checks.json')
commands=read('logs/build_commands.json')
assert all(c['exit_code']==0 for c in commands)
assert replay['exit_code']==0, 'Fresh replay must pass before this report is generated.'
for d in verified:
    assert sha(root/d['source'])==d['source_sha256'],d['declaration']
    assert set(d['axioms'])<={'propext','Classical.choice','Quot.sound'}
for p,digest in replay['project_source_sha256'].items():
    assert sha(root/p)==digest,p
assert sha(root/'manuscript/unified_research_paper.tex')==paper['source_sha256']
assert sha(root/'output/unified_research_paper.pdf')==paper['pdf_sha256']
assert len(verified)==registry['proof_integration']['strict_scoped_declarations']
assert not registry['semantic_denominator_complete']
for p in (root/'lean/Project').glob('*.lean'):
    s=p.read_text()
    assert not re.search(r'\b(sorry|admit|native_decide)\b|decide\s+\+native|^\s*(axiom|unsafe)\b',s,re.M),p
    assert 'set_option autoImplicit false' in s,p
assert not re.search(r'\bLean\b|formal.verification|formalization|machine.checked|proof.assistant|kernel.checked',(root/'output/unified_research_paper.txt').read_text(),re.I)
counts=collections.Counter(c['status'] for c in registry['claims'])
complete=[c for c in registry['claims'] if c['status']=='kernel_checked_faithful']
refuted=[c for c in registry['claims'] if c['status']=='refuted_original_with_checked_counterexample']
unfinished=(root/'audit/UNFINISHED_IDS.txt').read_text().splitlines()
n=len(verified); pending=len(unfinished)
assert pending==len(registry['claims'])-len(complete)-len(refuted)
lines=[
'# 交付说明：英文论文与部分形式化证明',
'',
'**全项目数学形式化尚未完成。** 本次交付可复现的证明工程、诚实的覆盖清单，以及独立编排的英文研究论文。不能把论文中的全部数学内容理解为已由 Lean 检查。',
'',
'## 阅读入口',
'',
'- [英文论文 PDF](output/unified_research_paper.pdf)：151 页，正文约 15 页，其余为按数学主题组织的证明附录及参考文献。',
'- [可编辑 LaTeX 源文件](manuscript/unified_research_paper.tex)：已在 Codex 内置编辑器成功编译；独立源文件，内含参考文献。',
'- [覆盖面板](audit/DASHBOARD.md)、[逐项登记表](audit/CLAIM_REGISTRY.md)、[未完成 ID 全表](audit/UNFINISHED_IDS.txt)。',
'- [证明入口](lean/VerifyAll.lean)、[实际类型与公理记录](technical/verified_declarations.json)、[可信边界说明](technical/ASSURANCE.md)。',
'- [复现步骤](REPRODUCE.md)、[关键源文件副本清单](audit/frozen_source_manifest.json)。',
'',
'## 当前可确认的状态',
'',
f'- 15 个数学模块、{n} 条命名证明声明通过严格构建、实际类型导出、传递公理检查和独立代理的源命题保真审查。',
'- 公理依赖仅为标准的 `propext`、`Classical.choice`、`Quot.sound`；数学工程没有 `sorry`、自定义公理或原生计算证明旁路。',
'- `leanchecker --fresh VerifyAll` 已成功重放整个导入环境。这仍是同一个 Lean 内核的复查，不是独立实现的证明检查器。',
f'- {len(registry["claims"])} 条已登记源记录中，{len(complete)} 条完整证明、{len(refuted)} 条有已检查反例，{pending} 条仍待形式化或纠错闭合。',
'- 原文自动抽取并去重的 118 条断言环境中，目前仅 1 条完整闭合；额外人工登记的 61 条推导、接口和纠错记录中，3 条完整证明。辅助声明数不等于原命题完成数。',
'- 初始扫描 5,293 个文件、1,065 个文本源、5,175 个候选位置；后续源快照与新增候选另列于审计目录。候选位置不是不同定理，全项目语义分母仍未确定。',
'',
'完整闭合的源命题为：',
'',
*[f'- `{c["id"]}`：{c["title"]}。' for c in complete],
'',
'已检查反例对应 `F07-erratum-external-norm-line`：`(2a+b)^2 ≤ 4a²+2b²` 在 `a=b=1` 处失败。另已证明修正版 `6a²+3b²`。这不等于推翻外部文献的整个定理。',
'',
'重要未完成部分包括完整层级率定理及上下界构造、保留矩的 LP/极小极大对偶、一般概率空间与停止时刻论证、Hilbert 字典到风险公式的连接、42 步 Adam 非线性见证、耦合 Adam 和标准误传播、实数数学与实验程序的对应证明。所有已登记缺项都有稳定 ID；不把其中任何一项隐含地视为已经证明。',
'',
'## 论文与实验范围',
'',
'论文按兼容性、信息、证据、结构替换、优化器状态和实际实验组织，纳入已稳定的第三轮来源。论文正文及附录不讨论 Lean、形式化审计或本次工程流程；技术说明保存在独立文件中。纸面证明仍需正常数学审阅，不能从少量已形式化结果推断全文正确。',
'',
'本任务没有重跑训练、产生新实验、重置计数或重新封存已暴露测试集。论文保留负面结果和条件：紧凑固定对照尚未满足预设的 CE 一致性准则；前缀曲率估计并不自动控制未来误差；条件包络正确也不意味着它足够窄或节省计算。',
'',
'最终论文经内置编辑器编译和独立 PDF 导出，导出日志无警告、未定义引用或溢出；抽查最终 PDF 的标题、目录、实验表、密集公式、后部定理和末页。',
'',
f'源清单截止时间（UTC）：`{registry["coverage_cutoff_utc"]}`。后续来源变更不自动属于本证据包。所有本任务写入均位于 `formal_verification_20261011/`，历史研究文件未由本任务改写。',
'',
'已冻结 179 个关键文本源文件的字节副本（约 2.38 MB）。另有一个早期第三轮接口文件的旧版本全文未能恢复；其旧哈希与不可得状态明确保留，未拿新版冒充旧版。详见源副本清单；这不表示旧版接口全文均已验证。',
'',
'## 下一轮工作的确定入口',
'',
'从未完成 ID 清单选取一个完整源命题，连同其模型识别和依赖证明一起闭合，再更新精确类型、公理报告和独立保真审查。不要用新建辅助记录缩小源命题分母。先补齐语义清点，才能对“全部数学”做完整性判断。',
]
(root/'README_ZH.md').write_text('\n'.join(lines)+'\n')
manifest={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'global_status':'partial',
          'semantic_denominator_complete':False,'registered_source_claims':len(registry['claims']),
          'complete_source_claims':len(complete),'source_statements_with_checked_counterexamples':len(refuted),
          'unfinished_registered_source_ids':pending,'verified_scoped_declarations':n,
          'kernel_replay_exit_code':replay['exit_code'],'independent_kernel_checker_run':False,
          'pdf_pages':paper['page_count'],'source_cutoff_utc':registry['coverage_cutoff_utc'],
          'pdf_visual_sample_pages':read('output/visual_review.json')['root_review_pages'],
          'paper_agent_visual_sample_pages':paper.get('sampled_visual_pages',[]),
          'status_counts':dict(counts),'files':{}}
paths=['README_ZH.md','REPRODUCE.md','technical/ASSURANCE.md','manuscript/unified_research_paper.tex',
       'output/unified_research_paper.pdf','audit/claim_registry.json','audit/DASHBOARD.md','audit/UNFINISHED_IDS.txt',
       'technical/verified_declarations.json','technical/lean_direct_dependencies.json','technical/kernel_replay.json',
       'technical/toolchain_provenance.json','output/visual_review.json','lean/lean-toolchain','lean/lakefile.toml','lean/lake-manifest.json',
       'lean/VerifyAll.lean','logs/build_commands.json','logs/native_latex_compile_final.json','paper_support/final_checks.json']
paths+= [str(p.relative_to(root)) for p in sorted((root/'lean/Project').glob('*.lean'))]
paths+= ['audit/frozen_source_manifest.json','audit/frozen_source_fidelity_check.json','audit/proof_critic.md','audit/paper_fidelity.md','audit/declaration_fidelity_reviews.json','audit/SCOPE_AND_DENOMINATOR.md','audit/technical_documentation_review.md']
paths+= [d['frozen_path'] for d in read('audit/frozen_source_manifest.json')['files'] if d.get('frozen_path')]
paths+= [str(p.relative_to(root)) for p in sorted((root/'scripts').glob('*')) if p.is_file()]
paths+= ['proof_notes/root_mapping.json','proof_notes/structural_mapping.json','proof_notes/structural_review.md','paper_support/mappings.json']
for path in paths:manifest['files'][path]={'sha256':sha(root/path),'bytes':(root/path).stat().st_size}
(root/'output/DELIVERY_MANIFEST.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({k:v for k,v in manifest.items() if k!='files'},indent=2))
