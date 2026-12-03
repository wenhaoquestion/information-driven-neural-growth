#!/usr/bin/env python3
"""Read-only identity/hash checks; writes entry reports only. No scientific replay."""
from pathlib import Path
from datetime import datetime, timezone
import csv
import hashlib
import json
import zipfile

WORK = Path('/Users/question/Documents/Codex/2026-10-06/task')
SOURCE = Path('/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应')
OUT = WORK / 'final_statistical_closure_work/review/entry'

STAGES = [
    ('phase8', 'phase8_research_work', 'phase8/research_20261007_v2', 'PHASE8_HANDOFF.json', 'deliverables', 'phase8_v2'),
    ('phase9', 'phase9_research_work', 'phase9/research_20261007', 'PHASE9_HANDOFF.json', 'items', 'phase9'),
    ('phase10', 'phase10_research_work', 'phase10/research_20261007', 'PHASE10_HANDOFF.json', 'items', 'phase10'),
    ('audit', 'cross_stage_audit_work', 'audit_20261007_phase8_10', 'CROSS_STAGE_AUDIT_HANDOFF.json', 'deliverables', 'cross_stage_audit_work'),
    ('pilot', 'additive_pilot_work', 'additive_pilot_20261007', 'PILOT_HANDOFF.json', 'library', 'additive_pilot_work'),
]
TITLES = {
    'phase8_curvature_hierarchy_v2.pdf': 'Polynomial Curvature and Weight Dependence in Optimal Cardinality Hierarchies',
    'phase8_decision_zh.pdf': 'Phase 8：曲率次数、权重与层级表示的研究决策（冻结v2，须伴随尺度勘误）',
    'phase8_v2_source_results_and_reviews.zip': 'Phase 8 v2 源稿、结果与审查包',
    'phase9_weighted_quartet.pdf': 'Sharp Weighted Four-State Hierarchy Prices for Polynomial Curvature',
    'phase9_result_zh.pdf': 'Phase 9：任意权重四状态的尖锐次数阶与神经分裂的适用边界',
    'phase9_source_results_and_reviews.zip': 'Phase 9 源稿、结果与审查包',
    'phase10_last_two_capacities.pdf': 'Quartet Reduction and Sharp Degree Bounds at the Last Two Capacities',
    'phase10_result_zh.pdf': 'Phase 10：任意源数的最后两个非平凡容量，尖锐阶仍由四状态控制',
    'phase10_source_results_and_reviews.zip': 'Phase 10 源稿、结果与审查包',
    'cross_stage_audit_zh.pdf': 'Phase 8–10 跨阶段对抗审查与研究决策',
    'phase8_scale_erratum_zh.pdf': 'Phase 8 v2 损失尺度措辞勘误',
    'cross_stage_audit_sources_and_evidence.zip': 'Phase 8–10 跨阶段审查源码与证据包',
    'additive_pilot_result_zh.pdf': '固定损失振幅下的加性风险与统计可辨性先导研究',
    'additive_pilot_sources_and_evidence.zip': '固定损失振幅先导研究源码与统计证据包',
}
SCOPES = {
    'phase8': '四等质量/固定正权重次数阶、固定生成元条件、任意有限源全容量上界；任意权重四点的历史未决差距已由Phase9关闭。',
    'phase9': '任意正权重四点容量2/3的尖锐阶；同源曲率坐标比较方法障碍；受限indicator-ReLU总体oracle等价及非转移反例。',
    'phase10': '任意N的容量(N−2,N−1)归约及N≥4一致尖锐阶；不替代Phase8全部范围或Phase9其他专题。',
    'audit': 'Phase8–10有范围独立审查、尺度措辞勘误和Phase9辅助记录来源限制；历史下一问题已由后续pilot限定回答。',
    'pilot': '固定实际损失振幅的十候选筛查；已知质量、公开特殊损失、预选内点n=2048的一次百万标签确认；统计结论待本轮独立最终复核。',
}
MAIN_PDF = {
    'phase8': 'curvature_hierarchy.pdf',
    'phase9': 'phase9_weighted_quartet.pdf',
    'phase10': 'phase10_last_two_capacities.pdf',
}

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def load(path):
    return json.loads(Path(path).read_text())

entries = []
checks = []
stage_notes = []
for stage, folder, source_folder, handoff_name, list_key, zip_root in STAGES:
    local_dir, source_dir = WORK / folder, SOURCE / source_folder
    handoff_path = local_dir / handoff_name
    handoff = load(handoff_path)
    receipt_path = local_dir / 'qa/library_delivery.json'
    records = {i['local_path']: i['record'] for i in load(receipt_path)['items']}
    package_item = next(i for i in handoff[list_key] if i['local_path'].endswith('.zip'))
    package_local = Path(package_item['local_path'])
    package_source = source_dir / package_local.relative_to(local_dir)
    stage_notes.append({
        'stage': stage,
        'handoff_path': str(handoff_path),
        'handoff_sha256': sha(handoff_path),
        'handoff_in_source_project': (source_dir / handoff_name).is_file(),
        'library_receipt_path': str(receipt_path),
        'library_receipt_sha256': sha(receipt_path),
        'source_package_path': str(package_source),
        'source_package_sha256': sha(package_source),
    })
    with zipfile.ZipFile(package_local) as z:
        crc_failure = z.testzip()
        checks.append({'check': 'zip_crc', 'stage': stage, 'members': len(z.namelist()), 'pass': crc_failure is None, 'first_failure': crc_failure})
        for item in handoff[list_key]:
            local = Path(item['local_path'])
            relative = local.relative_to(local_dir)
            source = source_dir / relative
            record = records[str(local)]
            library_version = item.get('version', item.get('current_version_number'))
            identity_match = (item['library_file_id'] == record['library_file_id'] and item['file_id'] == record['file_id'] and library_version == record['current_version_number'] and item['status'] == record['status'] == 'succeeded')
            digest = sha(local)
            source_digest = sha(source)
            expected = item.get('sha256', item.get('sha256_local'))
            if stage == 'pilot':
                expected = handoff['zip_sha256' if local.suffix == '.zip' else 'pdf_sha256']
            member, member_hash = None, None
            if local.suffix != '.zip':
                member = zip_root + '/' + relative.as_posix()
                member_hash = hashlib.sha256(z.read(member)).hexdigest()
            is_main = stage in MAIN_PDF and local.name in ('phase8_curvature_hierarchy_v2.pdf', 'phase9_weighted_quartet.pdf', 'phase10_last_two_capacities.pdf')
            manuscript_copy = local_dir / 'manuscript' / MAIN_PDF[stage] if is_main else None
            classification = ('source_evidence_package' if local.suffix == '.zip' else 'english_working_paper' if is_main else 'scale_erratum' if 'erratum' in local.name else 'statistical_pilot_report' if stage == 'pilot' else 'cross_stage_audit_report' if stage == 'audit' else 'chinese_research_brief')
            entry = {
                'id': local.stem,
                'stage': stage,
                'category': classification,
                'title': TITLES[local.name],
                'scope': SCOPES[stage],
                'local_path': str(local),
                'source_project_path': str(source),
                'sha256': digest,
                'source_project_sha256': source_digest,
                'source_project_bytes_equal': digest == source_digest,
                'local_bytes': local.stat().st_size,
                'handoff_sha256_expected': expected,
                'handoff_hash_match': digest == expected if expected is not None else None,
                'handoff_hash_missing_reason': 'Phase8 handoff未列文件hash；本轮以实际本地/源项目/包内字节交叉核对。' if expected is None else None,
                'library_file_id': item['library_file_id'],
                'file_id': item['file_id'],
                'version': library_version,
                'library_status_recorded': item['status'],
                'library_identity_agrees_between_local_handoff_and_receipt': identity_match,
                'library_verification_scope': '只读既有本地HANDOFF与qa/library_delivery.json身份字段相互核对；未查询Library现况、未下载远端字节。',
                'library_remote_byte_equality_verified': False,
                'library_recorded_bytes': record.get('file_size_bytes'),
                'library_size_equals_local': record.get('file_size_bytes') == local.stat().st_size,
                'source_package_local_path': str(package_local),
                'source_package_path': str(package_source),
                'source_package_sha256': sha(package_source),
                'archived_member': member,
                'archived_member_sha256': member_hash,
                'archived_member_matches_pdf': member_hash == digest if member is not None else None,
                'manuscript_pdf_path': str(manuscript_copy) if manuscript_copy else None,
                'manuscript_pdf_matches_output': sha(manuscript_copy) == digest if manuscript_copy else None,
                'completed_status': '既有冻结交付，文件身份与本地副本本轮核实。',
                'scientific_review_status': '统计结论待本轮独立最终复核。' if stage == 'pilot' else '已有内部复核；本入口整理不新增数学认证、外部同行评审或优先权认证。',
                'author_approval_verified': False,
                'metadata_evidence': [str(handoff_path), str(receipt_path)],
            }
            entries.append(entry)
            checks.append({'check': 'delivery_local_source_archive_identity', 'id': entry['id'], 'pass': identity_match and digest == source_digest and (expected is None or expected == digest) and (member is None or member_hash == digest) and (manuscript_copy is None or sha(manuscript_copy) == digest)})

build_reports = []
for stage, folder, source_folder, *_ in STAGES[:3]:
    local_dir = WORK / folder
    manifest = local_dir / ('qa/paper_build/source_manifest.json' if stage == 'phase8' else 'qa/paper_build/build_receipt.json')
    data = load(manifest)
    hashes = {k: v['sha256'] for k, v in data['sources'].items()} if stage == 'phase8' else data['manuscript_hashes']
    results = []
    for relative, expected in hashes.items():
        local = local_dir / 'manuscript' / relative
        source = SOURCE / source_folder / 'manuscript' / relative
        results.append({'path': str(local), 'source_project_path': str(source), 'expected_sha256': expected, 'actual_sha256': sha(local), 'source_sha256': sha(source), 'pass': sha(local) == expected == sha(source)})
    build_reports.append({'stage': stage, 'build_manifest': str(manifest), 'sha256': sha(manifest), 'all_recorded_manuscript_hashes_match': all(x['pass'] for x in results), 'items': results, 'scope': '核验既存构建清单与当前源文件；本轮未重新编译。'})

evidence_names = [
    ('PROTOCOL.json', '冻结候选、阈值、预算和确认程序'),
    ('theory/rational_certificates.json', '十候选严格总体尺度证书'),
    ('statistics/DERIVATION.md', '全后验置信覆盖与点态功效推导'),
    ('statistics/INTERIOR_2048_POWER_CERTIFICATE.json', '预选内点n2048点态功效证书'),
    ('statistics/confirmation/COUNTS_PUBLIC.json', '唯一确认的公共充分统计量'),
    ('statistics/confirmation/INFERENCE.json', '固定计数推断区间与冻结阈值决策'),
    ('statistics/confirmation/COMPLETED.json', '唯一确认完成收据'),
    ('CORRECTIONS_FOR_PARENT_ZH.md', '尺度与Phase9辅助来源逐句修正'),
]
evidence_entries = []
pilot_package = next(x for x in entries if x['id'] == 'additive_pilot_sources_and_evidence')
for relative, title in evidence_names:
    local = WORK / 'additive_pilot_work' / relative
    source = SOURCE / 'additive_pilot_20261007' / relative
    evidence_entries.append({'title': title, 'category': 'statistical_supplement_evidence', 'scope': '既有pilot材料，统计结论待本轮独立最终复核。', 'local_path': str(local), 'source_project_path': str(source), 'sha256': sha(local), 'source_project_sha256': sha(source), 'source_project_bytes_equal': sha(local) == sha(source), 'library_file_id': None, 'file_id': None, 'version': None, 'missing_library_identity_reason': '未发现该单独证据文件的Library身份；可由已交付pilot源码证据ZIP定位。', 'enclosing_source_package_id': pilot_package['id'], 'enclosing_library_file_id': pilot_package['library_file_id']})

correction_local = WORK / 'cross_stage_audit_work/corrections/PHASE8_DECISION_ZH_v2_1.md'
correction_source = SOURCE / 'audit_20261007_phase8_10/corrections/PHASE8_DECISION_ZH_v2_1.md'
companion_entries = [{'title': 'Phase8中文历史报告单句更正版v2.1', 'category': 'historical_report_wording_correction', 'scope': '只修正损失尺度一句；其他阶段进度和未来计划保留历史状态，不是当前总进度。', 'local_path': str(correction_local), 'source_project_path': str(correction_source), 'sha256': sha(correction_local), 'source_project_sha256': sha(correction_source), 'source_project_bytes_equal': sha(correction_local) == sha(correction_source), 'library_file_id': None, 'file_id': None, 'version': None, 'missing_library_identity_reason': '未发现单独Library身份，包含于跨阶段审查证据包。', 'enclosing_source_package_id': 'cross_stage_audit_sources_and_evidence', 'enclosing_library_file_id': 'libfile_d11e5be096f48191aa4f99176e3d84e9'}]

result = {
    'generated_utc': datetime.now(timezone.utc).isoformat(),
    'scope': 'Phase8/9/10、跨阶段审计和pilot既有交付入口；本轮最终统计闭环的新稿不在此历史入口表中。',
    'mutations': '仅写 final_statistical_closure_work/review/entry；未修改旧阶段/源项目，未RNG、训练、新实验、编译、安装或外部请求。',
    'remote_limit': 'Library ID/file ID/version只由本地成功回执核实；PDF可能含Library附加C2PA元数据，remote bytes不与local SHA256混同。',
    'statistical_review_status': '待本轮独立最终复核；本文件不代替该复核。',
    'entries': entries,
    'statistical_evidence_entries': evidence_entries,
    'companion_entries': companion_entries,
    'stage_metadata': stage_notes,
}
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'EXISTING_DELIVERABLE_ENTRIES.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
fields = ['id', 'stage', 'category', 'title', 'scope', 'local_path', 'source_project_path', 'sha256', 'library_file_id', 'file_id', 'version', 'source_package_path', 'source_project_bytes_equal', 'library_identity_agrees_between_local_handoff_and_receipt', 'library_remote_byte_equality_verified']
with (OUT / 'EXISTING_DELIVERABLE_ENTRIES.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
    writer.writeheader()
    writer.writerows(entries)
verification = {'generated_utc': result['generated_utc'], 'checks': checks, 'build_source_checks': build_reports, 'all_pass': all(x['pass'] for x in checks) and all(x['all_recorded_manuscript_hashes_match'] for x in build_reports) and all(x['source_project_bytes_equal'] for x in evidence_entries + companion_entries), 'scientific_conclusions_recomputed': False, 'remote_library_queried': False}
(OUT / 'LOCAL_BYTE_VERIFICATION.json').write_text(json.dumps(verification, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'deliverables': len(entries), 'statistical_evidence_files': len(evidence_entries), 'identity_and_byte_checks': len(checks), 'recorded_manuscript_files': sum(len(x['items']) for x in build_reports), 'all_pass': verification['all_pass'], 'outputs': ['EXISTING_DELIVERABLE_ENTRIES.json', 'EXISTING_DELIVERABLE_ENTRIES.csv', 'LOCAL_BYTE_VERIFICATION.json']}, ensure_ascii=False))
