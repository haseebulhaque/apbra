"""Canonical public v2 registration; frozen observations are not release facts."""
import hashlib,json,subprocess,re
from pathlib import Path
from fnmatch import fnmatchcase
G = {'apps/api/tests/conftest.py', 'apps/api/tests/test_foundry_private_preparation.py', 'apps/api/tests/test_foundry_report_runtime.py', 'apps/api/tests/test_native_case_files.py', 'apps/api/tests/test_native_contracts.py', 'apps/api/tests/test_native_response_integration.py', 'apps/api/tests/test_report_authorization_clock.py', 'docs/engineering/recovered-native-frozen-manifests.json', 'docs/engineering/recovered-native-public-registration.md', 'scripts/check_bootstrap.py', 'scripts/check_nv.py', 'scripts/check_recovered_native_registration.py', 'tasks/APBRA-160-recovered-account-public-v2.json', 'tasks/APBRA-183-native-organisation-public-v2.json', 'tasks/APBRA-183-recovered-native-registration-public-v2.json', 'tests/bootstrap/fixtures/settings-release-proof-c92d488-application.txt', 'tests/bootstrap/test_dispatch_audit_20261019_scope.py', 'tests/bootstrap/test_native_output_verification_20261019_scope.py', 'tests/bootstrap/test_recovered_native_registration_scope.py', 'tests/bootstrap/test_settings_release_proof_scope.py', 'tests/bootstrap/test_tenant_document_drafts_20261013_scope.py'}
Q = {'apps/api/alembic/versions/20261105_15_tenant_date_display.py', 'apps/api/alembic/versions/20261105_16_session_identity_contact.py', 'apps/api/alembic/versions/20261106_17_password_auth.py', 'apps/api/pyproject.toml', 'apps/api/src/apbra_api/api.py', 'apps/api/src/apbra_api/application.py', 'apps/api/src/apbra_api/config.py', 'apps/api/src/apbra_api/domain.py', 'apps/api/src/apbra_api/foundry_admin_reads.py', 'apps/api/src/apbra_api/foundry_agent_details.py', 'apps/api/src/apbra_api/foundry_browser_handoff.py', 'apps/api/src/apbra_api/foundry_browser_relay.py', 'apps/api/src/apbra_api/foundry_catalogue_lease.py', 'apps/api/src/apbra_api/foundry_memory_handoff.py', 'apps/api/src/apbra_api/foundry_private_preparation.py', 'apps/api/src/apbra_api/foundry_report_runtime.py', 'apps/api/src/apbra_api/main.py', 'apps/api/src/apbra_api/native_case_files.py', 'apps/api/src/apbra_api/native_goal_context.py', 'apps/api/src/apbra_api/native_response_api.py', 'apps/api/src/apbra_api/native_response_probe.py', 'apps/api/src/apbra_api/observability.py', 'apps/api/src/apbra_api/oidc_adapter.py', 'apps/api/src/apbra_api/password_auth.py', 'apps/api/src/apbra_api/persistence.py', 'apps/api/src/apbra_api/request_outputs.py', 'apps/api/src/apbra_api/tenant_date_display.py', 'apps/api/tests/conftest.py', 'apps/api/tests/test_authentication.py', 'apps/api/tests/test_foundry_admin_reads.py', 'apps/api/tests/test_foundry_agent_details.py', 'apps/api/tests/test_foundry_artifacts.py', 'apps/api/tests/test_foundry_browser_handoff.py', 'apps/api/tests/test_foundry_browser_relay.py', 'apps/api/tests/test_foundry_catalogue_lease.py', 'apps/api/tests/test_foundry_memory_handoff.py', 'apps/api/tests/test_foundry_private_preparation.py', 'apps/api/tests/test_foundry_report_runtime.py', 'apps/api/tests/test_migrations.py', 'apps/api/tests/test_native_case_files.py', 'apps/api/tests/test_native_contracts.py', 'apps/api/tests/test_native_goal_context.py', 'apps/api/tests/test_native_response_integration.py', 'apps/api/tests/test_observability.py', 'apps/api/tests/test_password_auth.py', 'apps/api/tests/test_report_authorization_clock.py', 'apps/api/tests/test_request_outputs.py', 'apps/api/tests/test_tenant_date_display.py', 'apps/api/uv.lock', 'apps/web/e2e/tenant-settings.spec.ts', 'apps/web/src/AdminUI.test.tsx', 'apps/web/src/AdminUI.tsx', 'apps/web/src/BusinessReportJourney.test.tsx', 'apps/web/src/BusinessReportJourney.tsx', 'apps/web/src/EnterpriseApp.tsx', 'apps/web/src/PasswordAccount.test.tsx', 'apps/web/src/PasswordAccount.tsx', 'apps/web/src/RequestOutputs.test.tsx', 'apps/web/src/RequestOutputs.tsx', 'apps/web/src/SavedAzureAnswer.test.tsx', 'apps/web/src/SavedAzureAnswer.tsx', 'apps/web/src/TenantDateTime.test.tsx', 'apps/web/src/TenantDateTime.tsx', 'apps/web/src/TenantObservability.test.tsx', 'apps/web/src/TenantObservability.tsx', 'apps/web/src/api.test.ts', 'apps/web/src/api.ts', 'apps/web/src/businessAgent.test.ts', 'apps/web/src/businessAgent.ts', 'apps/web/src/durableConversation.tsx', 'apps/web/src/durableGeneration.test.tsx', 'apps/web/src/durableGeneration.tsx', 'apps/web/src/privateCases.test.tsx', 'apps/web/src/privateCases.tsx', 'apps/web/src/style.css'}
N = {'apps/api/src/apbra_api/api.py', 'apps/api/src/apbra_api/password_auth.py', 'apps/api/alembic/versions/20261108_18_native_organisation.py', 'apps/api/src/apbra_api/domain.py', 'apps/web/src/api.ts', 'apps/api/tests/test_request_outputs.py', 'apps/web/src/privateCases.test.tsx', 'apps/web/src/privateCases.tsx', 'apps/api/tests/test_password_auth.py', 'apps/web/src/style.css', 'apps/api/src/apbra_api/persistence.py', 'apps/api/tests/test_migrations.py', 'apps/api/tests/test_native_organisation.py', 'apps/api/src/apbra_api/native_organisation.py', 'apps/api/src/apbra_api/application.py', 'apps/web/src/PasswordAccount.tsx', 'apps/web/src/PasswordAccount.test.tsx'}
R = 'agent/APBRA-DEVOPS/APBRA-183-public-governance'
QB = 'agent/APBRA-DEVOPS/APBRA-160-recovered-account-public-v2'
NB = 'agent/APBRA-DEVOPS/APBRA-183-native-organisation-public-v2'
RT = 'tasks/APBRA-183-recovered-native-registration-public-v2.json'
QT = 'tasks/APBRA-160-recovered-account-public-v2.json'
NT = 'tasks/APBRA-183-native-organisation-public-v2.json'
RT_SHA = '55f825a6d98eb7c6027bc060d9fefe75a7b3cb0f8b72bd9bcf63422400df494f'
QT_SHA = 'ad826b7b4c7c87a47538955d55a557c4b434de6de788a04a597617fb84751b90'
NT_SHA = '70ae82cf6d86de62c0f89806775aa2c40d6d8d6a64cf341124d92113d7bf877c'
SOURCE_SHA = '05882f360cdb4dbbe3a3492716b89af0a5e4b24e79a4e67fea00b394a46e7bcb'
MANIFEST = 'docs/engineering/recovered-native-frozen-manifests.json'
MANIFEST_SHA = '78fbc2dc6597d885344321cf668f8df28ffaa76ab5d27bc78a6746ed1e1d6433'
BASE = '444f4828c87a3a158fc102efae37196540cbbafa'
# Derive the old bootstrap edit pairs from their indentation and retained lines.
BOOT_EDITS = [(indent * ' ' + line, line) for indent, line in (
    (4, "'apps/web/e2e/tenant-settings.spec.ts',\n"),
    (4, "'tasks/APBRA-160-demo-ux.json',\n"),
    (4, "'tests/bootstrap/test_demo_ux_scope.py',\n"),
    (4, "('apbra-160-historical-business-shell','8388610',2,'b44375446b2ce03e03c22136aa0cd74938253a88ab0c27cb7bbac89fc6ea4304'),\n"),
    (4, "('apbra-160-conversational-ux-history','3932422',8,'c3eaabbceee9fa5f3f1f4cd18bfb4fe0f6a63a6b447731d920cac35bcbc6174a'),\n"),
    (4, "('apbra-160-future-native-platform','7864321',2,'10502b3d6cf59134982ec231ed0081aaac7a6c8a1cd070bdd3f969d366494444'),\n"),
    (4, "('apbra-160-use-cases-acceptance','3932402',5,'3faf1efa272470e3771f72f65d7a47e9d5026e12d31a689c19378f3ac9e644d5'),\n"),
    (4, "'apps/web/.env.example','apps/web/README.md',\n"),
    (4, "'apps/web/knowledge/accessibility-standards.md',\n"),
    (4, "'apps/web/knowledge/corporate-branding.md',\n"),
    (4, "'apps/web/knowledge/deployment-standards.md',\n"),
    (4, "'apps/web/knowledge/powerbi-modelling-standards.md',\n"),
    (4, "'apps/web/knowledge/report-design-standards.md',\n"),
    (4, "'apps/web/package-lock.json','apps/web/package.json',\n"),
    (4, "'apps/web/scripts/foundry-smoke.mjs','apps/web/src/App.test.tsx',\n"),
    (4, "'apps/web/src/App.tsx','apps/web/src/EnterpriseApp.tsx',\n"),
    (4, "'apps/web/src/archive.ts','apps/web/src/foundry.test.ts',\n"),
    (4, "'apps/web/src/foundry.ts','apps/web/src/genericFoundry.integration.test.ts',\n"),
    (4, "'apps/web/src/genericPowerBI.test.ts','apps/web/src/genericPowerBI.ts',\n"),
    (4, "'apps/web/src/guardrail.test.ts','apps/web/src/guardrail.ts',\n"),
    (4, "'apps/web/src/guardrailPolicy.json','apps/web/src/main.tsx',\n"),
    (4, "'apps/web/src/powerbi.test.ts','apps/web/src/powerbi.ts',\n"),
    (4, "'apps/web/src/rag.test.ts','apps/web/src/rag.ts','apps/web/src/raw.d.ts',\n"),
    (4, "'apps/web/src/requirements.test.ts','apps/web/src/requirements.ts',\n"),
    (4, "'apps/web/src/schemaIngestion.test.ts','apps/web/src/schemaIngestion.ts',\n"),
    (4, "'apps/web/src/style.css','apps/web/src/tenant.ts',\n"),
    (4, "'apps/web/src/validationProfile.json','apps/web/src/workflow.ts',\n"),
    (4, "'README.md','AGENTS.md','ARCHITECTURE.md','REQUIREMENTS.md',\n"),
    (4, "'DATA-MODEL.md','AI-RAG-SPEC.md','POWERBI-GENERATION-SPEC.md',\n"),
    (4, "'MVP-ACCEPTANCE-CRITERIA.md','docs/source-register.json',\n"),
    (4, "'agents/catalog.json','tasks/APBRA-85-bootstrap.json',\n"),
    (4, "'contracts/engineering/task-contract.schema.json',\n"),
    (4, "'contracts/engineering/agent-catalog.schema.json',\n"),
    (4, "'.github/CODEOWNERS','.github/pull_request_template.md',\n"),
    (4, "'.github/workflows/bootstrap.yml','requirements-bootstrap.txt',\n"),
    (4, "'docs/engineering/repository-controls.md','docs/engineering/codex-handoff.md',\n"),
    (4, "'docs/decisions/implementation-baseline.md','tests/bootstrap/test_bootstrap.py',\n"),
    (4, "'PLANNER','ARCH','DEV-BE','DEV-FE','AI','RAG','PBI',\n"),
    (4, "'QA','SEC','REVIEW','DEVOPS','DOCS')}\n"),
    (8, "not path.startswith('/')and all(p not in('','.','..')for p in path.split('/'))\n"),
    (8, "task.get('task_id') in {'APBRA-163', 'APBRA-164'} and\n"),
    (8, "path == 'tests/bootstrap/test_ci_policy.py' and\n"),
    (8, "path in task['allowed_paths']\n"),
    (8, "any(matches(path, p) for p in task['allowed_paths']) and\n"),
    (8, "any(matches(path, p) for p in card['allowed_paths'])\n"),
    (4, "registered['branch'],registered['base_commit'])!=('APBRA-160','APBRA-DEVOPS','0.1',branch,base):\n"),
    (5, "rows[0].get('status'))!=(content_id,version,'ACCEPTED')or digest(rows[0])!=expected):\n"),
    (16, "[row.get('id') for row in appended_rows] !=\n"),
    (12, "active_branch == 'agent/APBRA-DEVOPS/APBRA-163-durable-conversation-evidence-acceptance' and\n"),
    (24, "'mvp1-invited-private-case-foundation',\n"),
    (24, "'mvp1-invited-private-case-foundation-scope-amendment']:\n"),
    (24, "'mvp1-durable-conversation-evidence-acceptance',\n"),
    (24, "'mvp1-durable-conversation-evidence-acceptance-ci-amendment',\n"),
    (24, "'mvp1-durable-conversation-evidence-acceptance-historical-capacity-fixture']:\n"),
    (24, "model_led_flexible_delivery_task['agent_card_version']) != ('APBRA-174', 'APBRA-DEVOPS', '0.1'):\n"),
    (24, "model_led_flexible_delivery_task['owner_acceptance']) != ('IMPLEMENTATION', 'READY_FOR_IMPLEMENTATION', 'RECORDED'):\n"),
    (39, "if source['id'] == MODEL_LED_FLEXIBLE_DELIVERY_SOURCE_ID), None)\n"),
    (41, "if source['id'] == MODEL_LED_FLEXIBLE_DELIVERY_AMENDMENT_SOURCE_ID), None)\n"),
    (40, "if source['id'] == MODEL_LED_FLEXIBLE_DELIVERY_CI_CAPACITY_SOURCE_ID), None)\n"),
    (24, "deployment_portability_entitlement_docs_task['agent_card_version']) != ('APBRA-175', 'APBRA-DEVOPS', '0.1'):\n"),
    (24, "deployment_portability_entitlement_docs_task['owner_acceptance']) != ('IMPLEMENTATION', 'READY_FOR_IMPLEMENTATION', 'RECORDED'):\n"),
    (20, "(DEPLOYMENT_PORTABILITY_SOURCE_ID, '9568258', DEPLOYMENT_PORTABILITY_SOURCE_SHA256),\n"),
    (20, "(ENTITLEMENT_ARCHITECTURE_SOURCE_ID, '9535525', ENTITLEMENT_ARCHITECTURE_SOURCE_SHA256),\n"),
    (32, "package_source.get('version') != 1 or package_source.get('status') != 'ACCEPTED'):\n"),
    (24, "owner_onboarding_identity_docs_task['agent_card_version']) != ('APBRA-176', 'APBRA-DOCS', '0.1'):\n"),
    (24, "owner_onboarding_identity_docs_task['owner_acceptance']) != ('IMPLEMENTATION', 'READY_FOR_IMPLEMENTATION', 'RECORDED'):\n"),
    (20, "(OWNER_ONBOARDING_IDENTITY_SOURCE_ID, '4030847', 4, OWNER_ONBOARDING_IDENTITY_SOURCE_SHA256),\n"),
    (20, "(OWNER_ONBOARDING_REQUIREMENTS_SOURCE_ID, '3932362', 7, OWNER_ONBOARDING_REQUIREMENTS_SOURCE_SHA256),\n"),
    (24, "candidate_source_safety_task['agent_card_version']) != ('APBRA-108', 'APBRA-DEVOPS', '0.1'):\n"),
    (24, "len(candidate_source_safety_task['allowed_paths']) != len(CANDIDATE_SOURCE_SAFETY_PATHS)):\n"),
    (24, "candidate_source_safety_task['owner_acceptance']) != ('IMPLEMENTATION', 'READY_FOR_IMPLEMENTATION', 'RECORDED'):\n"),
    (12, "root, catalog, sources, filename='APBRA-160-provider-retrieval.json', label='provider retrieval',\n"),
    (12, "branch=PROVIDER_RETRIEVAL_BRANCH, base='e3f782535e41bef1034222227ef706e1cf0bfac1', paths=PROVIDER_RETRIEVAL_PATHS,\n"),
    (12, "count_label='29')\n"),
    (12, "root, catalog, sources, filename='APBRA-160-foundry-host.json', label='Foundry host',\n"),
    (12, "branch=FOUNDRY_HOST_BRANCH, base='78346bb7d253e7f649858f4a251a04d8663670b7', paths=FOUNDRY_HOST_PATHS,\n"),
    (12, "count_label='six')\n"),
    (12, "root, catalog, sources, filename='APBRA-160-foundry-qualification.json', label='Foundry qualification',\n"),
    (12, "branch=FOUNDRY_QUALIFICATION_BRANCH, base='3f27674158d0924545ccf9f9f70e549c0292377b', paths=FOUNDRY_QUALIFICATION_PATHS,\n"),
    (12, "count_label='three')\n"),
    (20, "foundry_schema_task, sort_keys=True, separators=(',', ':'),\n"),
    (20, "foundry_schema_task['task_id'],\n"),
    (20, "foundry_schema_task['assigned_agent'],\n"),
    (20, "foundry_schema_task['agent_card_version'],\n"),
    (16, ") != ('APBRA-160', 'APBRA-DEVOPS', '0.1'):\n"),
    (20, "set(foundry_schema_task['allowed_paths']) != FOUNDRY_SCHEMA_PATHS\n"),
    (20, "or len(foundry_schema_task['allowed_paths']) != len(FOUNDRY_SCHEMA_PATHS)\n"),
    (20, "foundry_schema_task['task_mode'],\n"),
    (20, "foundry_schema_task['readiness'],\n"),
    (20, "foundry_schema_task['owner_acceptance'],\n"),
    (24, "foundry_schema_task[section], sort_keys=True, separators=(',', ':'),\n"),
    (20, "demo_ux_task, sort_keys=True, separators=(',', ':'),\n"),
    (20, "demo_ux_task['task_id'], demo_ux_task['assigned_agent'],\n"),
    (20, "demo_ux_task['agent_card_version'], demo_ux_task['branch'],\n"),
    (20, "demo_ux_task['base_commit'],\n"),
    (20, "'APBRA-160', 'APBRA-DEVOPS', '0.1', DEMO_UX_BRANCH,\n"),
    (20, "'6ad7ee7e2d6a16fb71cc8f05ebf35f3affaf49a7',\n"),
    (20, "set(demo_ux_task['allowed_paths']) != DEMO_UX_PATHS\n"),
    (20, "or len(demo_ux_task['allowed_paths']) != len(DEMO_UX_PATHS)\n"),
    (20, "or any('*' in path for path in demo_ux_task['allowed_paths'])\n"),
    (20, "demo_ux_task['task_mode'], demo_ux_task['readiness'],\n"),
    (20, "demo_ux_task['owner_acceptance'],\n"),
    (24, "demo_ux_task[section], sort_keys=True, separators=(',', ':'),\n"),
    (28, "row.get('content_id'), row.get('version'), row.get('status')\n"),
    (20, "private_content_storage_task, sort_keys=True, separators=(',', ':')\n"),
    (20, "private_content_storage_task['task_id'],\n"),
    (20, "private_content_storage_task['assigned_agent'],\n"),
    (20, "private_content_storage_task['agent_card_version'],\n"),
    (20, "set(private_content_storage_task['allowed_paths']) != PRIVATE_CONTENT_STORAGE_PATHS\n"),
)] + [
    ("nv=runpy.run_path(Path(__file__).parent/'check_nv.py')\n", "nv=runpy.run_path(Path(__file__).parent/'check_nv.py')\npn=runpy.run_path(Path(__file__).parent/'check_recovered_native_registration.py') if (Path(__file__).parent/'check_recovered_native_registration.py').is_file() else None\n"),
    ("        nvt,ne=nv['bind'](root,catalog,sources,bound_provider_registration);errors+=ne\n", "        nvt,ne=nv['bind'](root,catalog,sources,bound_provider_registration);errors+=ne\n        pa,na,pg,pe=pn['bind'](root,catalog,sources,schema_errors,task_errors) if pn else (None,None,None,[]);errors+=pe\n"),
    ("        registered_tasks = {registered['task_id']: registered for registered, _ in\n", "        if pn:bound_authorities+=((pa,pn['scope'](root,'Q')),(na,pn['scope'](root,'N')),(pg,pn['scope'](root,'G')))\n        registered_tasks = {registered['task_id']: registered for registered, _ in\n"),
    ('        if changed_paths is not None and changed_paths:\n', "        if pn and active_task_id=='APBRA-183':registered_tasks['APBRA-183']=pg if active_branch==pn['R'] else na if active_branch==pn['branch'](root,'N') else None\n        if pn and active_task_id=='APBRA-160' and active_branch==pn['branch'](root,'Q'):registered_tasks['APBRA-160']=pa\n        if changed_paths is not None and changed_paths:\n"),
    ("            errors+=nv['errors'](nvt,active_branch,changed_paths)\n", "            errors+=nv['errors'](nvt,active_branch,changed_paths)\n            if pn:errors+=pn['errors'](root,pa,na,pg,active_branch,changed_paths)\n"),
    ('        errors += workflow_errors(workflow_text)\n', "        errors += workflow_errors(pn['workflow_projection'](root,workflow_text) if pn else workflow_text)\n"),
]
# End retained bootstrap edit pairs.
# Derive the historical public-v2 inverse from the original bootstrap table.
def _historical_native_inverse():
    return (
        '\n'
        '# Exact additive public-v2 inverse; historical fixtures need no future helper.\n'
        'PUBLIC_BOOT_EDITS = '
        + repr(BOOT_EDITS)
        + '\n'
        'def strip_public_bootstrap(source):\n'
        '    if not any(after in source for _,after in PUBLIC_BOOT_EDITS):return source\n'
        '    for before,after in reversed(PUBLIC_BOOT_EDITS):\n'
        "        if source.count(after)!=1:raise ValueError('Public canonical inverse differs')\n"
        '        source=source.replace(after,before,1)\n'
        '    return source\n'
        '\n'
        'PUBLIC_DISPATCH_TEST_EDIT = (\'        current=(ROOT/name).read_text()\\n\', "        current=(ROOT/name).read_text()\\n        native=ROOT/\'scripts/check_recovered_native_registration.py\'\\n        if native.is_file():current=__import__(\'runpy\').run_path(native)[\'historical_fixture_source\'](name,current)\\n")\n'
        'def strip_public_dispatch_test(source):\n'
        '    before,after=PUBLIC_DISPATCH_TEST_EDIT\n'
        '    if after not in source:return source\n'
        "    if source.count(after)!=1:raise ValueError('Public historical dispatch test inverse differs')\n"
        '    return source.replace(after,before,1)\n'
    )


NV_EDITS = [
    (
        (
            'def strip_hooks(source):\n'
        ),
        (
            'def strip_hooks(source):\n'
            '    source=strip_public_bootstrap(source)\n'
        ),
    ),
    (
        (
            "        identity,branch,paths=c['delivery_context'](root)\n"
        ),
        (
            "        identity,branch,paths=c['delivery_context'](root)\n"
            "        public=Path(__file__).with_name('check_recovered_native_registration.py')\n"
            '        if public.is_file():\n'
            "            qualified=runpy.run_path(public)['qualified_paths'](root,c,identity,branch,paths,OVERLAP,CANDIDATE)\n"
            '            if qualified:return qualified\n'
        ),
    ),
    (
        (
            'def strip_dispatch_test_changes(source):return inverse(source,DISPATCH_TEST_EDITS)\n'
        ),
        (
            'def strip_dispatch_test_changes(source):return inverse(strip_public_dispatch_test(source),DISPATCH_TEST_EDITS)\n'
        ),
    ),
    ("", _historical_native_inverse()),
]
# End historical public-v2 inverse.

def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def safe(root,name):
    p=root/name
    return p.is_file() and not p.is_symlink() and not any(x.is_symlink() for x in p.parents if x==root or root in x.parents)
def git(root,*args):return subprocess.check_output(['git','-C',str(root),*args],stderr=subprocess.DEVNULL,timeout=10)
def ancestor(root,sha,ref):return subprocess.run(['git','-C',str(root),'merge-base','--is-ancestor',sha,ref],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10).returncode==0
def inverse(source,edits):
    if not any(after in source for _,after in edits):return source
    for before,after in reversed(edits):
        if source.count(after)!=1:raise ValueError('Public registration inverse differs')
        source=source.replace(after,before,1)
    return source
def strip_bootstrap(source):return inverse(source,BOOT_EDITS)
def strip_nv(source):return inverse(source,NV_EDITS)
LOGICAL_INVENTORY_SHA = 'db613c1753e914f598e00d566a8e453f321387e710181bc900c9dbf7b22eaa0e'
PRIVACY_PATHS = {'tasks/APBRA-160-business-journey-20261104.json', 'tasks/APBRA-160-business-registration-20261104.json'}
REG_FIXTURES = {'apps/api/tests/conftest.py', 'apps/api/tests/test_foundry_private_preparation.py', 'apps/api/tests/test_foundry_report_runtime.py', 'apps/api/tests/test_native_case_files.py', 'apps/api/tests/test_native_contracts.py', 'apps/api/tests/test_native_response_integration.py', 'apps/api/tests/test_report_authorization_clock.py'}

def parse_inventory(rows,expected_paths):
    if type(rows) is not list:raise ValueError('Checksum inventory is not an array')
    result={}
    for row in rows:
        if type(row) is not list or len(row)!=2:raise ValueError('Checksum inventory row is not a path/hash pair')
        path,sha=row
        if type(path) is not str or type(sha) is not str or re.fullmatch(r'[0-9a-f]{64}',sha) is None:raise ValueError('Checksum inventory types/hash format differ')
        if path in result:raise ValueError('Checksum inventory contains duplicate paths')
        result[path]=sha
    if set(result)!=expected_paths:raise ValueError('Checksum inventory literal paths differ')
    return result
def manifest(root):
    if not safe(root,MANIFEST):raise ValueError('Frozen manifest missing or symlink')
    raw=(root/MANIFEST).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=MANIFEST_SHA:raise ValueError('Frozen observed manifest differs')
    value=json.loads(raw)
    if value.get('schema_version')!=2 or value.get('hash_inventory_format')!='path-sha256-pairs-v1':raise ValueError('Frozen checksum inventory format differs')
    for key,paths in [('account_files',Q),('native_files',N),('privacy_originals_sha256',PRIVACY_PATHS),('registration_fixture_files',REG_FIXTURES)]:value[key]=parse_inventory(value[key],paths)
    logical={key:value[key] for key in ['account_files','native_files','privacy_originals_sha256','registration_fixture_files']}
    if digest(logical)!=LOGICAL_INVENTORY_SHA:raise ValueError('Frozen logical path/hash associations differ')
    return value
def ready(task):return task is not None and (task.get('task_mode'),task.get('readiness'),task.get('owner_acceptance'))==('IMPLEMENTATION','READY_FOR_IMPLEMENTATION','RECORDED')
def bind(root,catalog,sources,schema_errors,task_errors):
    errors=[];tasks=[]
    for name,key,branch,paths,sha in [(QT,'APBRA-160',QB,Q,QT_SHA),(NT,'APBRA-183',NB,N,NT_SHA),(RT,'APBRA-183',R,G,RT_SHA)]:
        if not (root/name).exists() and not (root/name).is_symlink():tasks.append(None);continue
        if not safe(root,name):errors.append('Public v2 task is missing or symlink');tasks.append(None);continue
        try:
            task=json.loads((root/name).read_text())
            faults=schema_errors(json.loads((root/'contracts/engineering/task-contract.schema.json').read_text()),task)
            if not faults:faults+=task_errors(task,catalog,sources)
            if digest(task)!=sha:faults.append('Public v2 exact task binding differs')
            if (task.get('task_id'),task.get('assigned_agent'),task.get('agent_card_version'),task.get('branch'),task.get('base_commit'))!=(key,'APBRA-DEVOPS','0.1',branch,BASE):faults.append('Public v2 identity/base/branch differs')
            if set(task.get('allowed_paths',[]))!=paths or len(task.get('allowed_paths',[]))!=len(paths):faults.append('Public v2 literal scope differs')
            if any(fnmatchcase(name,pattern) for name in task.get('allowed_paths',[]) for pattern in task.get('restricted_paths',[])):faults.append('Public v2 allowed/restricted scope conflict')
            if digest(sources)!=SOURCE_SHA:faults.append('Historical source register changed')
            errors+=faults;tasks.append(task if not faults and ready(task) else None)
        except (ValueError,OSError,KeyError,TypeError):errors.append('Public v2 task unreadable');tasks.append(None)
    if any(task is not None for task in tasks):
        try:manifest(root)
        except (ValueError,OSError,KeyError,TypeError):errors.append('Public v2 frozen manifest invalid')
    return (*tasks,errors)
def files_match(root,files,ref=None):
    try:
        for name,expected in files.items():
            if ref is None:
                if not safe(root,name):return False
                raw=(root/name).read_bytes()
            else:raw=git(root,'show',ref+':'+name)
            if hashlib.sha256(raw).hexdigest()!=expected:return False
        return True
    except (OSError,subprocess.SubprocessError):return False
def registration_published(root):
    try:
        if not ancestor(root,BASE,'HEAD') or not ancestor(root,BASE,'origin/main'):return False
        if not all(safe(root,name) and git(root,'show','origin/main:'+name)==(root/name).read_bytes() for name in G-REG_FIXTURES):return False
        frozen=manifest(root)
        # Only complete released product source can transition these seven TEST paths.
        released=files_match(root,frozen['account_files'],'origin/main') or files_match(root,{**frozen['account_files'],**frozen['native_files']},'origin/main')
        expected={name:frozen['account_files'][name] for name in REG_FIXTURES} if released else frozen['registration_fixture_files']
        return files_match(root,expected,'origin/main')
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError):return False
def parent_released(root):
    return registration_published(root) and files_match(root,manifest(root)['account_files'],'origin/main')
def errors(root,parent,native,registration,branch,paths):
    if branch not in (R,QB,NB):return []
    if branch==R:
        if registration is None or paths!=G:return ['Public registration requires exact G21 governance-only scope']
        if not ancestor(root,BASE,'HEAD'):return ['Public registration base ancestry missing']
        return [] if files_match(root,manifest(root)['registration_fixture_files']) else ['Public registration test fixtures differ from their frozen phase']
    if not paths:return ['Public product phase is empty']
    if branch==QB:
        if parent is None:return ['Recovered Q75 implementation authority is not accepted; corrected financial/source version required']
        if not paths<=Q:return ['Recovered product requires exact finite Q75-only scope']
    else:
        if native is None or parent is None:return ['Native P17 requires accepted native and corrected parent source authority']
        if not paths<=N:return ['Native product requires finite P17-only scope']
    if registration is None or not registration_published(root):return ['Public product registration is not effective on actual main']
    frozen=manifest(root)
    if branch==QB:
        return [] if files_match(root,frozen['account_files']) else ['Recovered product differs from frozen reviewed source']
    if not parent_released(root):return ['Native product requires actually released frozen Q75 source on real main']
    combined={**frozen['account_files'],**frozen['native_files']}
    return [] if files_match(root,combined) else ['Native product differs from frozen reviewed source']
def qualified_paths(root,c,identity,branch,paths,overlap,candidate):
    try:
        if (identity,branch,paths)!=c['delivery_context'](root):return set()
        parent,native,registration,faults=bind(root,json.loads((root/'agents/catalog.json').read_text()),json.loads((root/'docs/source-register.json').read_text()),c['schema_errors'],c['task_errors'])
        if faults or parent is None or registration is None:return set()
        if not all(ancestor(root,candidate,ref) for ref in ('HEAD','origin/main')):return set()
        for name,expected in overlap.items():
            if hashlib.sha256(git(root,'show',candidate+':'+name)).hexdigest()!=expected:return set()
        faults,_=c['check'](root,active_task_id=identity,active_branch=branch,changed_paths=paths)
        if faults:return set()
        frozen=manifest(root)
        if branch in (QB,NB):
            if identity!=('APBRA-160' if branch==QB else 'APBRA-183') or errors(root,parent,native,registration,branch,paths):return set()
            return set(overlap)
        # Read-only historical supersession requires actual published frozen bytes,
        # never just a branch label or a hash from an unmerged candidate.
        for files in [{**frozen['account_files'],**frozen['native_files']},frozen['account_files']]:
            if not registration_published(root) or not files_match(root,files,'origin/main'):continue
            protected={name:files.get(name,expected) for name,expected in overlap.items()}
            if files_match(root,protected):return set(overlap)
        return set()
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError):return set()

FIXTURE_BEFORE = "            gitdir = ROOT / '.git'\n            (source / '.git').write_text('gitdir: ' + str(gitdir.resolve()) + '\\n')\n"
FIXTURE_AFTER = "            gitdir = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', '--absolute-git-dir'], text=True).strip()\n            (source / '.git').write_text('gitdir: ' + gitdir + '\\n')\n"
def historical_fixture_source(name,source):
    if name!='tests/bootstrap/test_tenant_document_drafts_20261013_scope.py':return source
    if V3 is not None:source=V3['strip_historical_tenant_adapter'](source)
    if source.count(FIXTURE_AFTER)!=1 or FIXTURE_BEFORE in source:raise ValueError('Historical fixture producer inverse differs')
    return source.replace(FIXTURE_AFTER,FIXTURE_BEFORE,1)

PUBLIC_NATIVE_TEST_EDITS = [("['git','log','-1','--no-merges','--format=%H','HEAD','--','scripts/check_nv.py']", "['git','log','-1','--no-merges','--format=%H','444f4828c87a3a158fc102efae37196540cbbafa','--','scripts/check_nv.py']"), ("for name in H['P']:self.assertEqual(subprocess.check_output(['git','show',governance+':'+name],cwd=ROOT),(ROOT/name).read_bytes())", "for name in H['P']:self.assertEqual(subprocess.check_output(['git','show',governance+':'+name],cwd=ROOT),runpy.run_path(ROOT/'scripts/check_recovered_native_registration.py')['historical_native_source'](ROOT,name))")]
PUBLIC_DISPATCH_TEST_EDIT = ('        current=(ROOT/name).read_text()\n', "        current=(ROOT/name).read_text()\n        native=ROOT/'scripts/check_recovered_native_registration.py'\n        if native.is_file():current=__import__('runpy').run_path(native)['historical_fixture_source'](name,current)\n")
PUBLIC_HISTORY_HASHES = dict([('scripts/check_bootstrap.py', '9de4749e114784768df6e3b1da3cd9351b1b21cdbdc609477decb864beaf97c2'), ('scripts/check_dispatch_audit_20261019.py', 'c6f6c3183cc46999da41c0a1664c9d284512af2a8f30bbc8150aea77774bef2e'), ('scripts/check_gp.py', '16ef88d898ba8e3da9ead68c94f9f4544f128b5585ae9dae305c523ace11d06b'), ('scripts/check_nv.py', '26f16c49170602baff75dec1c30fdec30290791fdfdcf5a28eea53aa44d5378c'), ('scripts/check_sc.py', '2e7d43054fd2cd880b2c242a5f0acefd220286047025f1ac4f642cd09ff7ae78'), ('scripts/check_sp.py', 'c7a90d65744af1b61cdc63319722cb76c7fd7742d5eb4e9ba7611b87fd0c0213'), ('tasks/APBRA-160-native-output-verification-20261019.json', '8b1fb495ae3aedf11bc6b01c2fb9307fe9d98917478813b3c6657fa4c78ec141'), ('tests/bootstrap/test_dispatch_audit_20261019_scope.py', '22f4b9ab86bd9363d76ea8de9c1aee35b23edfa5e7ad1aa5607fa9c2af6a41fe'), ('tests/bootstrap/test_native_output_verification_20261019_scope.py', '70091afe9773a53b56b06ec32740f96e0a57831d6fbb1450c89dba4382bd2194')])

def historical_native_source(root,name):
    if name not in PUBLIC_HISTORY_HASHES or not safe(root,name):raise ValueError('Historical native readback path differs')
    source=(root/name).read_text()
    if name=='scripts/check_bootstrap.py':source=strip_bootstrap(source)
    elif name=='scripts/check_nv.py':source=strip_nv(source)
    elif name=='tests/bootstrap/test_dispatch_audit_20261019_scope.py':source=inverse(source,[PUBLIC_DISPATCH_TEST_EDIT])
    elif name=='tests/bootstrap/test_native_output_verification_20261019_scope.py':source=inverse(source,PUBLIC_NATIVE_TEST_EDITS)
    raw=source.encode()
    if hashlib.sha256(raw).hexdigest()!=PUBLIC_HISTORY_HASHES[name]:raise ValueError('Historical native readback bytes differ')
    return raw

# V3 is a separately bound CI/source version; v2 task/manifests remain immutable.
V3_PATH = 'scripts/check_ci_browser_registration_v3.py'
V3_HELPER_SHA = '0226cfb94e9c723b1f88459d897ea702fe130a8f742f68d4c66519f2c950d116'
V3_TASKS = ('tasks/APBRA-183-ci-browser-registration-v3.json', 'tasks/APBRA-160-recovered-account-public-v3.json', 'tasks/APBRA-183-native-organisation-public-v3.json')
V3_BRANCHES = {'G': R, 'Q': 'agent/APBRA-DEVOPS/APBRA-160-recovered-account-public-v3', 'N': 'agent/APBRA-DEVOPS/APBRA-183-native-organisation-public-v3'}
_v2_bind = bind
_v2_errors = errors
_v3_file = Path(__file__).with_name('check_ci_browser_registration_v3.py')
V3 = __import__('runpy').run_path(_v3_file) if _v3_file.is_file() else None

def v3_present(root):
    return any((root/name).exists() or (root/name).is_symlink() for name in V3_TASKS)

def v3_safe(root):
    return V3 is not None and safe(root,V3_PATH) and hashlib.sha256((root/V3_PATH).read_bytes()).hexdigest()==V3_HELPER_SHA

def scope(root,kind):
    if v3_present(root):
        if not v3_safe(root):return set()
        # Only the seven explicit TEST overlaps belong first to registration.
        # Declared product task paths remain complete; no runtime path is shifted.
        return V3['Q']-V3['REG_FIXTURES'] if kind=='Q' else V3[kind]
    return {'G':G,'Q':Q,'N':N}[kind]

def branch(root,kind):
    return V3_BRANCHES[kind] if v3_present(root) else {'G':R,'Q':QB,'N':NB}[kind]

def bind(root,catalog,sources,schema_errors,task_errors):
    if v3_present(root):
        if not v3_safe(root):return None,None,None,['V3 canonical helper missing, mutated or unsafe']
        return V3['bind'](root,catalog,sources,schema_errors,task_errors)
    return _v2_bind(root,catalog,sources,schema_errors,task_errors)

def errors(root,parent,native,registration,active_branch,paths):
    if active_branch in (V3_BRANCHES['Q'],V3_BRANCHES['N']) or (active_branch==R and v3_present(root)):
        if not v3_present(root) or not v3_safe(root):return ['V3 task/helper/manifest authority missing']
        return V3['errors'](root,parent,native,registration,active_branch,paths)
    return _v2_errors(root,parent,native,registration,active_branch,paths)

def workflow_projection(root,text):
    return V3['workflow_projection'](root,text) if V3 is not None else text

# Runtime and historical readback qualification select one complete authority version.
_v2_qualified_paths = qualified_paths
_v2_registration_published = registration_published
_v2_parent_released = parent_released

def registration_published(root):
    if v3_present(root):return v3_safe(root) and V3['registration_published'](root)
    return _v2_registration_published(root)

def parent_released(root):
    if v3_present(root):return v3_safe(root) and V3['parent_released'](root)
    return _v2_parent_released(root)

def qualified_paths(root,checker,identity,active_branch,paths,overlap,candidate):
    if v3_present(root) or active_branch in (V3_BRANCHES['Q'],V3_BRANCHES['N']):
        if not v3_present(root) or not v3_safe(root):return set()
        return V3['qualified_paths'](root,checker,identity,active_branch,paths,overlap,candidate)
    return _v2_qualified_paths(root,checker,identity,active_branch,paths,overlap,candidate)

# Accepted finite stages; all original helpers, pins and maps above are retained.
FINITE_STAGES = [('184', 'scripts/native_invitation_scope.py', '0240b66f84bf96f8b30d2fa7c4ad66e62b897aad657dc8302eeb426d4bdd7e6d', 'tasks/APBRA-184-native-invitations.json', 'docs/source-register-apbra184.json', 'docs/decisions/native-invitation-acceptance.md')]
FINITE_BOOT_HOOK = "        nt,nf=pn['stage_authorities'](root,catalog,schema_errors,task_errors,active_task_id,active_branch,changed_paths) if pn else ((),[]);errors+=nf;bound_authorities=bound_authorities+nt  # 184\n"
FINITE_BOOT_BASE_SHA = "6a6674e1d86b2e9f83c0f6a263130c53d8771f700bcc5169fa146f2f76ff4c4b"
FINITE_NV_BASE_SHA = "cbbf837ad996d00b85dd592c9b39a13bba319218adbedba830140c0c4cc50049"
FINITE_NV_APPEND = '\n# Exact finite-stage inverse; historical fixtures need no future helper.\nFINITE_BOOT_HOOK = "        nt,nf=pn[\'stage_authorities\'](root,catalog,schema_errors,task_errors,active_task_id,active_branch,changed_paths) if pn else ((),[]);errors+=nf;bound_authorities=bound_authorities+nt  # 184\\n"\n_finite_prior_strip_public_bootstrap = strip_public_bootstrap\n\ndef strip_public_bootstrap(source):\n    if "pn[\'stage_authorities\']" in source:\n        if source.count(FINITE_BOOT_HOOK)!=1:\n            raise ValueError("Finite stage bootstrap hook missing, duplicate or inexact")\n        source=source.replace(FINITE_BOOT_HOOK,"",1)\n    return _finite_prior_strip_public_bootstrap(source)\n'
_finite_modules = {}
_finite_prior_strip_bootstrap = strip_bootstrap
_finite_prior_strip_nv = strip_nv
_finite_prior_qualified_paths = qualified_paths

def finite_strip_bootstrap(source):
    if source.count(FINITE_BOOT_HOOK)!=1:
        raise ValueError("Finite bootstrap inverse missing, duplicate or inexact")
    restored=source.replace(FINITE_BOOT_HOOK,"",1)
    if hashlib.sha256(restored.encode()).hexdigest()!=FINITE_BOOT_BASE_SHA:
        raise ValueError("Finite bootstrap inverse changed original bytes")
    return restored

def strip_bootstrap(source):
    if "pn['stage_authorities']" in source:source=finite_strip_bootstrap(source)
    return _finite_prior_strip_bootstrap(source)

def finite_strip_nv(source):
    if source.count(FINITE_NV_APPEND)!=1:
        raise ValueError("Finite native inverse missing, duplicate or inexact")
    restored=source.replace(FINITE_NV_APPEND,"",1)
    if hashlib.sha256(restored.encode()).hexdigest()!=FINITE_NV_BASE_SHA:
        raise ValueError("Finite native inverse changed original bytes")
    return restored

def strip_nv(source):
    if "FINITE_BOOT_HOOK" in source:source=finite_strip_nv(source)
    return _finite_prior_strip_nv(source)

def finite_modules(root):
    modules=[];faults=[]
    for key,name,expected,task,source,adr in FINITE_STAGES:
        paths=(name,task,source,adr)
        if not any((root/p).exists() or (root/p).is_symlink() for p in paths):continue
        if not all(safe(root,p) for p in paths):
            faults.append(key+" incomplete or unsafe finite-stage packet");continue
        raw=(root/name).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=expected:
            faults.append(key+" finite helper differs");continue
        cachekey=(str(root.resolve()),name,expected)
        if cachekey not in _finite_modules:_finite_modules[cachekey]=__import__('runpy').run_path(root/name)
        modules.append(_finite_modules[cachekey])
    return modules,faults

def stage_authorities(root,catalog,schema_errors,task_errors,identity,branch,paths):
    modules,faults=finite_modules(root);authorities=()
    if modules:
        try:
            finite_strip_bootstrap((root/'scripts/check_bootstrap.py').read_text())
            finite_strip_nv((root/'scripts/check_nv.py').read_text())
        except (OSError,ValueError):faults.append("Finite canonical integration/preimage differs")
    for module in modules:
        bound,errors=module['bind'](root,catalog,schema_errors,task_errors,identity,branch,paths)
        authorities=authorities+bound;faults+=errors
    return authorities,faults

def qualified_paths(root,checker,identity,active_branch,paths,overlap,candidate):
    modules,faults=finite_modules(root)
    if faults:return set()
    for module in modules:
        if identity=='APBRA-'+module['KEY'] and active_branch in (module['R'],module['B']):
            return module['qualified_paths'](root,checker,identity,active_branch,paths,overlap,candidate)
    return _finite_prior_qualified_paths(root,checker,identity,active_branch,paths,overlap,candidate)

# APBRA-160 v7 registration extension. The existing inverses still verify their original hashes.
V7_REGISTRATION_BRANCH = "agent/APBRA-DEVOPS/APBRA-160-foundry-v7-registration"
V7_BOOT_HOOK = "        if pn and active_task_id=='APBRA-160' and active_branch==pn['V7_REGISTRATION_BRANCH']:\n            registered_tasks['APBRA-160']=next((t for t,_ in nt if t['branch']==active_branch),None)\n"
V7_BOOT_PREIMAGE = "52645c0d15c915b3e95e92575411434a9e1f766f73e6ac264c8b804f2e6d1313"
V7_NV_MARKER = "\n# APBRA-160 v7 native historical inverse.\n"
V7_NV_PREIMAGE = "8656ae1ba85d2a0be6d612630ae4f08782f8f22c93b9652da4e18f1c452e43fd"
V7_NV_ADDEND = "9eaecb3dd4ec1bd836b7d4b030bbfe14c1d4ac0f8ddc7e41957017cb5013d617"
V7_HELPER = "scripts/check_foundry_v7_scope.py"
V7_HELPER_SHA = "ab2efab7f487f342f05e4bf1bd32bdbe66e668a29212a21b11925e6a47002b33"
V7_FILES = {
    V7_HELPER,
    "docs/decisions/foundry-v7-qualification.md",
    "docs/source-register-apbra160-v7.json",
    "tasks/APBRA-160-foundry-v7-qualification-20261124.json",
    "tests/bootstrap/test_foundry_v7_scope.py",
}
_pre_v7_finite_bootstrap = finite_strip_bootstrap
_pre_v7_finite_nv = finite_strip_nv
_pre_v7_stage_authorities = stage_authorities
_v7_modules = {}


def remove_v7_bootstrap_hook(source):
    if source.count(V7_BOOT_HOOK) != 1:
        raise ValueError("v7 canonical hook missing, duplicate or inexact")
    return source.replace(V7_BOOT_HOOK, "", 1)


def strip_v7_bootstrap(source):
    restored = remove_v7_bootstrap_hook(source)
    if hashlib.sha256(restored.encode()).hexdigest() != V7_BOOT_PREIMAGE:
        raise ValueError("v7 canonical hook inverse changed the previous bytes")
    return restored


def strip_v7_nv(source):
    if source.count(V7_NV_MARKER) != 1:
        raise ValueError("v7 native hook missing, duplicate or inexact")
    restored, marker, tail = source.partition(V7_NV_MARKER)
    if (hashlib.sha256(restored.encode()).hexdigest() != V7_NV_PREIMAGE
            or hashlib.sha256((marker + tail).encode()).hexdigest() != V7_NV_ADDEND):
        raise ValueError("v7 native hook or its previous bytes differ")
    return restored


def finite_strip_bootstrap(source):
    if "V7_REGISTRATION_BRANCH" in source:
        source = strip_v7_bootstrap(source)
    return _pre_v7_finite_bootstrap(source)


def finite_strip_nv(source):
    if V7_NV_MARKER in source:
        source = strip_v7_nv(source)
    return _pre_v7_finite_nv(source)


def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    authorities, faults = _pre_v7_stage_authorities(
        root, catalog, schema_errors, task_errors, identity, branch, paths,
    )
    if not (any((root / path).exists() or (root / path).is_symlink() for path in V7_FILES)
            or (branch or "").startswith("agent/APBRA-DEVOPS/APBRA-160-foundry-v7-")):
        return authorities, faults
    try:
        if not all(safe(root, path) for path in V7_FILES | {
            "scripts/check_bootstrap.py", "scripts/check_nv.py",
            "scripts/check_recovered_native_registration.py",
        }):
            raise ValueError("Missing or unsafe v7 governance path")
        strip_v7_bootstrap((root / "scripts/check_bootstrap.py").read_text())
        strip_v7_nv((root / "scripts/check_nv.py").read_text())
        helper = root / V7_HELPER
        if hashlib.sha256(helper.read_bytes()).hexdigest() != V7_HELPER_SHA:
            raise ValueError("v7 scope helper hash differs")
        key = str(root.resolve())
        if key not in _v7_modules:
            _v7_modules[key] = __import__("runpy").run_path(helper)
        bound, errors = _v7_modules[key]["bind"](
            root, catalog, schema_errors, task_errors, identity, branch, paths,
        )
    except (OSError, ValueError, KeyError, TypeError):
        return authorities, faults + ["APBRA-160 v7 exact authority or historical integration differs"]
    return authorities + bound, faults + errors


V7_RECOVERED_MARKER = '\n# APBRA-160 v7 registration extension. The existing inverses still verify their original hashes.\n'
V7_RECOVERED_PREIMAGE = "ac236229b06da685e248b98b1f39dfde20cb313d99e2376e5db625e311f75610"
_pre_v7_qualified_paths = qualified_paths


def strip_v7_recovered(source):
    if source.count(V7_RECOVERED_MARKER) != 1:
        raise ValueError("v7 recovered hook missing, duplicate or inexact")
    previous, _, _ = source.partition(V7_RECOVERED_MARKER)
    if hashlib.sha256(previous.encode()).hexdigest() != V7_RECOVERED_PREIMAGE:
        raise ValueError("v7 recovered hook inverse changed the previous bytes")
    return previous


def qualified_paths(root, checker, identity, active_branch, paths, overlap, candidate):
    if active_branch != V7_REGISTRATION_BRANCH:
        return _pre_v7_qualified_paths(root, checker, identity, active_branch, paths, overlap, candidate)
    if not v3_safe(root):
        return set()
    try:
        helper = root / V7_HELPER
        if not safe(root, V7_HELPER) or hashlib.sha256(helper.read_bytes()).hexdigest() != V7_HELPER_SHA:
            return set()
        origin = str(root.resolve())
        if origin not in _v7_modules:
            _v7_modules[origin] = __import__("runpy").run_path(helper)
        project = {
            "scripts/check_bootstrap.py": strip_v7_bootstrap,
            "scripts/check_nv.py": strip_v7_nv,
            "scripts/check_recovered_native_registration.py": strip_v7_recovered,
        }
        return _v7_modules[origin]["qualified_prior_release"](
            root, checker, identity, active_branch, paths, overlap, candidate, V3, project,
        )
    except (OSError, ValueError, KeyError, TypeError):
        return set()

# Separate APBRA-85 registration for the APBRA-164 browser test successor.
BROWSER_REG_BRANCH = "agent/APBRA-DEVOPS/APBRA-85-protected-report-browser-registration"
BROWSER_PRODUCT_BRANCH = "agent/APBRA-DEVOPS/APBRA-164-protected-report-browser-stabilisation"
BROWSER_MARKER = b"\n# Separate APBRA-85 registration for the APBRA-164 browser test successor.\n"
BROWSER_BOOT_HOOK = "        if pn and pn['browser_maintenance_branch'](active_branch):registered_tasks[active_task_id]=next((t for t,_ in nt if t['branch']==active_branch),None)\n"
BROWSER_BOOT_PREIMAGE = "b720e986c000c4e11f91ae5acb499cf717c11c16e0e52d029d96d7a969fc9bdd"
BROWSER_RECOVERED_PREIMAGE = "428ee9f72b746e2b9cec2893395b40a0c16a7da300c5695cf714973d4696a0cf"
BROWSER_HELPER = "scripts/check_protected_report_browser_registration.py"
BROWSER_HELPER_SHA = "08ae498ec47f5d85dee481ace67d7b1628b8c72cf8481c0bdf5ccbbff6c45f46"
BROWSER_PACKET = {
    BROWSER_HELPER,
    "tasks/APBRA-164-protected-report-browser-stabilisation-20261124.json",
    "tests/bootstrap/test_protected_report_browser_registration.py",
}
_pre_browser_remove_v7_bootstrap = remove_v7_bootstrap_hook
_pre_browser_strip_v7_recovered = strip_v7_recovered
_pre_browser_stage_authorities = stage_authorities
_pre_browser_qualified_paths = qualified_paths
_browser_modules = {}


def browser_maintenance_branch(branch):
    return branch in (BROWSER_REG_BRANCH, BROWSER_PRODUCT_BRANCH)


def remove_browser_bootstrap_hook(source):
    if source.count(BROWSER_BOOT_HOOK) != 1:
        raise ValueError("Browser registration canonical hook missing, duplicate or inexact")
    return source.replace(BROWSER_BOOT_HOOK, "", 1)


def remove_v7_bootstrap_hook(source):
    if "browser_maintenance_branch" in source:
        source = remove_browser_bootstrap_hook(source)
    return _pre_browser_remove_v7_bootstrap(source)


def strip_browser_bootstrap(source):
    restored = remove_browser_bootstrap_hook(source.decode()).encode()
    if hashlib.sha256(restored).hexdigest() != BROWSER_BOOT_PREIMAGE:
        raise ValueError("Browser registration canonical preimage differs")
    return restored


def strip_browser_recovered(source):
    if source.count(BROWSER_MARKER) != 1:
        raise ValueError("Browser registration recovered marker missing or duplicate")
    restored = source.split(BROWSER_MARKER, 1)[0]
    if hashlib.sha256(restored).hexdigest() != BROWSER_RECOVERED_PREIMAGE:
        raise ValueError("Browser registration recovered preimage differs")
    return restored


def strip_v7_recovered(source):
    if BROWSER_MARKER.decode() in source:
        source = strip_browser_recovered(source.encode()).decode()
    return _pre_browser_strip_v7_recovered(source)


def browser_packet_present(root, branch, paths):
    return (
        browser_maintenance_branch(branch)
        or bool(paths and paths & BROWSER_PACKET)
        or any((root / name).exists() or (root / name).is_symlink() for name in BROWSER_PACKET)
    )


def browser_module(root):
    if not all(safe(root, name) for name in BROWSER_PACKET | {
        "scripts/check_bootstrap.py", "scripts/check_recovered_native_registration.py", V7_HELPER,
    }):
        raise ValueError("Browser registration packet missing or unsafe")
    strip_browser_bootstrap((root / "scripts/check_bootstrap.py").read_bytes())
    strip_browser_recovered((root / "scripts/check_recovered_native_registration.py").read_bytes())
    helper = root / BROWSER_HELPER
    if hashlib.sha256(helper.read_bytes()).hexdigest() != BROWSER_HELPER_SHA:
        raise ValueError("Browser registration helper bytes differ")
    if hashlib.sha256((root / V7_HELPER).read_bytes()).hexdigest() != V7_HELPER_SHA:
        raise ValueError("Original v7 helper bytes differ")
    key = str(root.resolve())
    if key not in _browser_modules:
        _browser_modules[key] = __import__("runpy").run_path(helper)
    if key not in _v7_modules:
        _v7_modules[key] = __import__("runpy").run_path(root / V7_HELPER)
    return _browser_modules[key], _v7_modules[key]["raw"]


def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    authorities, faults = _pre_browser_stage_authorities(
        root, catalog, schema_errors, task_errors, identity, branch, paths,
    )
    if not browser_packet_present(root, branch, paths):
        return authorities, faults
    try:
        module, raw = browser_module(root)
        selected, errors = module["bind"](
            root, raw, V3, catalog, schema_errors, task_errors, identity, branch, paths,
        )
        return authorities + selected, faults + errors
    except (OSError, ValueError, KeyError, TypeError):
        return authorities, faults + ["Protected-report browser registration packet or exact integration differs"]


def qualified_paths(root, checker, identity, active_branch, paths, overlap, candidate):
    if not browser_packet_present(root, active_branch, paths):
        return _pre_browser_qualified_paths(root, checker, identity, active_branch, paths, overlap, candidate)
    try:
        module, raw = browser_module(root)
        # For prior registered lanes, preserve their own verified evidence whenever it applies.
        if not browser_maintenance_branch(active_branch):
            prior = _pre_browser_qualified_paths(root, checker, identity, active_branch, paths, overlap, candidate)
            if prior:
                return prior
        if not v3_safe(root):
            return set()
        projections = {
            "scripts/check_bootstrap.py": strip_browser_bootstrap,
            "scripts/check_recovered_native_registration.py": strip_browser_recovered,
        }
        return module["qualified"](
            root, checker, raw, V3, projections, (identity, active_branch, paths), overlap, candidate,
        )
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError, RecursionError):
        return set()

# APBRA-85 browser delivery context correction. Keep the entire PR188 prefix.
BROWSER_CONTEXT_MARKER = b"\n# APBRA-85 browser delivery context correction. Keep the entire PR188 prefix.\n"
BROWSER_CONTEXT_BASE_SHA = "d0ffc959dfcfe515c43d1c7f8c7bd3cc8701802b59aee7dbeb6a838eca8c9873"
BROWSER_CONTEXT_BRANCH = "agent/APBRA-DEVOPS/APBRA-85-browser-delivery-context"
BROWSER_CONTEXT_HELPER = "scripts/check_protected_report_browser_context.py"
BROWSER_CONTEXT_HELPER_SHA = "4ce3991701f9073890aabf63743eb668aee7b8438783705d7dc0466fd737d54d"
BROWSER_CONTEXT_FILES = {BROWSER_CONTEXT_HELPER, "tests/bootstrap/test_protected_report_browser_context.py"}
_pre_context_browser_branch = browser_maintenance_branch
_pre_context_stage_authorities = stage_authorities
_pre_context_qualified_paths = qualified_paths
_browser_context_modules = {}


def browser_maintenance_branch(branch):
    return branch == BROWSER_CONTEXT_BRANCH or _pre_context_browser_branch(branch)


def browser_context_present(root, branch, paths):
    return (
        branch == BROWSER_CONTEXT_BRANCH
        or bool(paths and paths & BROWSER_CONTEXT_FILES)
        or any((root / name).exists() or (root / name).is_symlink() for name in BROWSER_CONTEXT_FILES)
    )


def strip_browser_context(source):
    if source.count(BROWSER_CONTEXT_MARKER) != 1:
        raise ValueError("Browser delivery context marker missing or duplicate")
    prefix = source.split(BROWSER_CONTEXT_MARKER, 1)[0]
    if hashlib.sha256(prefix).hexdigest() != BROWSER_CONTEXT_BASE_SHA:
        raise ValueError("Browser delivery context PR188 preimage differs")
    return prefix


def browser_context_module(root):
    if not all(safe(root, name) for name in BROWSER_CONTEXT_FILES):
        raise ValueError("Missing or unsafe browser delivery context packet")
    old, raw = browser_module(root)
    strip_browser_context(raw(root, "scripts/check_recovered_native_registration.py"))
    helper = root / BROWSER_CONTEXT_HELPER
    if hashlib.sha256(helper.read_bytes()).hexdigest() != BROWSER_CONTEXT_HELPER_SHA:
        raise ValueError("Browser delivery context helper bytes differ")
    key = str(root.resolve())
    if key not in _browser_context_modules:
        _browser_context_modules[key] = __import__("runpy").run_path(helper)
    return _browser_context_modules[key], old, raw


def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    if not browser_context_present(root, branch, paths):
        return _pre_context_stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths)
    authorities, faults = _pre_browser_stage_authorities(
        root, catalog, schema_errors, task_errors, identity, branch, paths,
    )
    try:
        module, old, raw = browser_context_module(root)
        selected, errors = module["bind"](
            root, old, raw, V3, catalog, schema_errors, task_errors, identity, branch, paths,
        )
        return authorities + selected, faults + errors
    except (OSError, ValueError, KeyError, TypeError):
        return authorities, faults + ["Browser delivery context packet or exact integration differs"]


def qualified_paths(root, checker, identity, branch, paths, overlap, candidate):
    if not browser_context_present(root, branch, paths):
        return _pre_context_qualified_paths(root, checker, identity, branch, paths, overlap, candidate)
    try:
        module, old, raw = browser_context_module(root)
        if not browser_maintenance_branch(branch):
            prior = _pre_context_qualified_paths(root, checker, identity, branch, paths, overlap, candidate)
            if prior:
                return prior
        if not v3_safe(root):
            return set()
        return module["qualified"](
            root, old, raw, V3, checker, (identity, branch, paths), overlap, candidate,
        )
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError, RecursionError):
        return set()

# APBRA-160 v7 metadata issuance. Preserve the original registration and inverses.
METADATA_ISSUANCE_MARKER = b"\n# APBRA-160 v7 metadata issuance. Preserve the original registration and inverses.\n"
METADATA_BOOT_HOOK = "        if pn and pn['issued_v7_branch'](active_branch):registered_tasks[active_task_id]=pn['metadata_task'](nt,active_branch)\n"
METADATA_BOOT_PREIMAGE = 'fbee1b21f7a17cff347227c2ec820b7e3f764a57302f4eea483bda112ab69b2f'
METADATA_RECOVERED_PREIMAGE = '61ac9f362a90082a69d33d9f0cb4b27e47073813dbe860df4deb18480093e091'
METADATA_SCOPE_HELPER = "scripts/check_foundry_v7_metadata_issuance.py"
METADATA_SCOPE_SHA = "f55a0010fb3d43319112cb896d7af3f825a6255765492a66390be25873bc0daf"
METADATA_PACKET = {
    METADATA_SCOPE_HELPER,
    "tasks/APBRA-160-foundry-v7-metadata-issuance-20261124.json",
    "tests/bootstrap/test_foundry_v7_metadata_issuance.py",
}
METADATA_PRODUCT_BRANCH = "agent/APBRA-DEVOPS/APBRA-160-foundry-v7-metadata"
METADATA_ISSUANCE_BRANCH = METADATA_PRODUCT_BRANCH + "-issuance-finite-context"
_pre_metadata_remove_browser_hook = remove_browser_bootstrap_hook
_pre_metadata_stage_authorities = stage_authorities
_pre_metadata_qualified_paths = qualified_paths
_metadata_modules = {}


def issued_v7_branch(branch):
    return branch in (METADATA_ISSUANCE_BRANCH, METADATA_PRODUCT_BRANCH)


def metadata_task(authorities, branch):
    return next((task for task, _ in authorities if task['branch'] == branch), None)


def remove_metadata_bootstrap_hook(source):
    if source.count(METADATA_BOOT_HOOK) != 1:
        raise ValueError("Metadata issuance bootstrap hook missing, duplicate or inexact")
    return source.replace(METADATA_BOOT_HOOK, "", 1)


def remove_browser_bootstrap_hook(source):
    # Restore the specific next selector before the earlier structural inverse.
    if "issued_v7_branch" in source:
        source = remove_metadata_bootstrap_hook(source)
    return _pre_metadata_remove_browser_hook(source)


def strip_metadata_bootstrap(source):
    restored = remove_metadata_bootstrap_hook(source.decode()).encode()
    if hashlib.sha256(restored).hexdigest() != METADATA_BOOT_PREIMAGE:
        raise ValueError("Metadata issuance canonical preimage differs")
    return restored


def strip_metadata_recovered(source):
    if source.count(METADATA_ISSUANCE_MARKER) != 1:
        raise ValueError("Metadata issuance recovered marker missing or duplicate")
    restored = source.split(METADATA_ISSUANCE_MARKER, 1)[0]
    if hashlib.sha256(restored).hexdigest() != METADATA_RECOVERED_PREIMAGE:
        raise ValueError("Metadata issuance recovered preimage differs")
    return restored


def metadata_packet_present(root, active_branch, paths):
    return (
        issued_v7_branch(active_branch)
        or bool(paths and paths & METADATA_PACKET)
        or any((root / name).exists() or (root / name).is_symlink() for name in METADATA_PACKET)
    )


def metadata_module(root):
    if not all(safe(root, name) for name in METADATA_PACKET | {
        "scripts/check_bootstrap.py", "scripts/check_recovered_native_registration.py",
    }):
        raise ValueError("Metadata issuance packet missing or unsafe")
    strip_metadata_bootstrap((root / "scripts/check_bootstrap.py").read_bytes())
    strip_metadata_recovered((root / "scripts/check_recovered_native_registration.py").read_bytes())
    helper = root / METADATA_SCOPE_HELPER
    if hashlib.sha256(helper.read_bytes()).hexdigest() != METADATA_SCOPE_SHA:
        raise ValueError("Metadata issuance helper bytes differ")
    if not safe(root, V7_HELPER) or hashlib.sha256((root / V7_HELPER).read_bytes()).hexdigest() != V7_HELPER_SHA:
        raise ValueError("Original v7 scope helper bytes differ")
    key = str(root.resolve())
    if key not in _metadata_modules:
        _metadata_modules[key] = __import__("runpy").run_path(helper)
    if key not in _v7_modules:
        _v7_modules[key] = __import__("runpy").run_path(root / V7_HELPER)
    return _metadata_modules[key], _v7_modules[key]


def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    authorities, faults = _pre_metadata_stage_authorities(
        root, catalog, schema_errors, task_errors, identity, branch, paths,
    )
    if not metadata_packet_present(root, branch, paths):
        return authorities, faults
    try:
        module, old = metadata_module(root)
        selected, errors = module["bind"](root, old, catalog, schema_errors, task_errors, identity, branch, paths)
        if branch == METADATA_PRODUCT_BRANCH and selected and not errors:
            # The unmodified registration remains dormant on its own.
            if faults.count(module["UNISSUED"]) != 1:
                raise ValueError("Original v7 metadata denial differs")
            faults = [fault for fault in faults if fault != module["UNISSUED"]]
        return authorities + selected, faults + errors
    except (OSError, ValueError, KeyError, TypeError):
        return authorities, faults + ["Foundry v7 metadata issuance packet or exact integration differs"]


def metadata_browser_witness(root, checker, context, overlap, candidate, module, old):
    """Retain the verified browser release across the independently bound v7 layer."""
    branch, paths = context[1:]
    if branch == METADATA_ISSUANCE_BRANCH:
        if paths != module["ISSUANCE_PATHS"] or module["ref"](root, module["MAIN"]) != module["BASE"]:
            return set()
        if not module["candidate_head"](root, module["BASE"], paths, old["raw"]):
            return set()
    elif not module["released_issuance"](root, old["raw"]):
        return set()

    browser, original, raw = browser_context_module(root)
    wrapper = "scripts/check_recovered_native_registration.py"
    canonical = "scripts/check_bootstrap.py"
    projections = {
        wrapper: (METADATA_ISSUANCE_MARKER, strip_metadata_recovered),
        canonical: (METADATA_BOOT_HOOK.encode(), strip_metadata_bootstrap),
    }

    def projected_raw(origin, name):
        current = raw(origin, name)
        return projections[name][1](current) if name in projections else current

    def matches(origin, selected, commit, read):
        # Compare the two strictly governed prefixes and every other source.
        # The exact next issuance layer was already verified above.
        for name in selected & projections.keys():
            current = original["git"](origin, "show", commit + ":" + name)
            mode = original["git"](origin, "ls-tree", commit, "--", name).split(b" ", 1)[0]
            marker, inverse = projections[name]
            if marker in current:
                current = inverse(current)
            if mode != b"100644" or current != read(origin, name):
                return False
        return original["matches"](origin, selected - projections.keys(), commit, read)

    previous = dict(original, matches=matches)
    prior = browser["qualified"](
        root, previous, projected_raw, V3, checker, context, overlap, candidate,
    )
    if prior or context[0] != "APBRA-184":
        return prior

    # The exact metadata release was verified above. Read the existing browser
    # snapshot through the committed main version of just the invitation paths.
    # Both the original browser and invitation witnesses must still pass.
    modules, faults = finite_modules(root)
    invitation = next((stage for stage in modules if stage["KEY"] == "184"), None)
    main = module["ref"](root, module["MAIN"])
    if (
        faults or invitation is None or branch != invitation["B"] or paths != invitation["P"]
        or module["changed"](root, main, "HEAD") != paths
        or module["git"](root, "status", "--porcelain", "--untracked-files=all", "-z")
        or not module["matches_commit"](root, paths, "HEAD", projected_raw)
    ):
        return set()

    def invitation_files_match(origin, expected, ref=None):
        if ref is not None:
            return V3["files_match"](origin, expected, ref)
        scoped = {name: digest for name, digest in expected.items() if name in paths}
        unchanged = {name: digest for name, digest in expected.items() if name not in paths}
        return (
            V3["files_match"](origin, unchanged)
            and V3["files_match"](origin, scoped, main)
        )

    historical = dict(V3, files_match=invitation_files_match)
    earlier = browser["qualified"](
        root, previous, projected_raw, historical, checker, context, overlap, candidate,
    )
    if earlier != set(overlap):
        return set()
    return invitation["qualified_paths"](root, checker, *context, overlap, candidate)


def qualified_paths(root, checker, identity, active_branch, paths, overlap, candidate):
    if not metadata_packet_present(root, active_branch, paths):
        return _pre_metadata_qualified_paths(root, checker, identity, active_branch, paths, overlap, candidate)
    try:
        module, old = metadata_module(root)
        if not v3_safe(root):
            return set()
        context = (identity, active_branch, paths)
        prior = metadata_browser_witness(root, checker, context, overlap, candidate, module, old)
        if prior != set(overlap):
            return set()
        return prior | module["metadata_successor"](root, checker, context, old)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError, RecursionError):
        return set()

# APBRA-85 invitation release readback. Retain the complete PR192 sources.
INVITATION_READBACK_MARKER = b"\n# APBRA-85 invitation release readback. Retain the complete PR192 sources.\n"
INVITATION_READBACK_BASE = "b58dbf6825dabbdf3c007aca672d1e38615ca5e8"
INVITATION_READBACK_BRANCH = "agent/APBRA-DEVOPS/APBRA-85-native-invitation-release-readback"
INVITATION_READBACK_WRAPPER_SHA = "06273888ff552a742320efbf51777923d65ecf0eaf49bf856910105db05ae6bd"
INVITATION_READBACK_METADATA_SHA = "9e611ddd17553bcbc6c9e541225102e68bc5e79bed36745b0990553b381a781d"
INVITATION_READBACK_HELPER = "scripts/check_native_invitation_release_readback.py"
INVITATION_READBACK_HELPER_SHA = "7c40af1fcfccd4eca4d3a7df8f16b4b67feb8c53bc830e039a5e3cfd9021a37b"
INVITATION_READBACK_TESTS = "tests/bootstrap/test_native_invitation_release_readback.py"
INVITATION_READBACK_ADDITIONS = {INVITATION_READBACK_HELPER, INVITATION_READBACK_TESTS}
INVITATION_READBACK_WRAPPER = "scripts/check_recovered_native_registration.py"
_pre_readback_browser_branch = browser_maintenance_branch
_pre_readback_metadata_module = metadata_module
_pre_readback_stage_authorities = stage_authorities
_pre_readback_qualified_paths = qualified_paths
_invitation_readback_modules = {}


def browser_maintenance_branch(branch):
    return branch == INVITATION_READBACK_BRANCH or _pre_readback_browser_branch(branch)


def strip_invitation_readback_wrapper(source):
    if source.count(INVITATION_READBACK_MARKER) != 1:
        raise ValueError("Invitation readback wrapper marker missing or duplicate")
    previous = source.split(INVITATION_READBACK_MARKER, 1)[0]
    if hashlib.sha256(previous).hexdigest() != INVITATION_READBACK_WRAPPER_SHA:
        raise ValueError("Invitation readback wrapper PR192 preimage differs")
    return previous


def strip_invitation_readback_metadata(source):
    changes = (
        (b"def released_issuance(root, raw, *, issuance_matches=matches_commit):",
         b"def released_issuance(root, raw):", 1),
        (b"and issuance_matches(root, ISSUANCE_PATHS,", b"and matches_commit(root, ISSUANCE_PATHS,", 2),
        (b"identity, branch, paths,\n         *, issuance_matches=matches_commit):",
         b"identity, branch, paths):", 1),
        (b"def metadata_successor(root, checker, context, old, *, issuance_matches=matches_commit):",
         b"def metadata_successor(root, checker, context, old):", 1),
        (b'released_issuance(root, old["raw"], issuance_matches=issuance_matches)',
         b'released_issuance(root, old["raw"])', 2),
    )
    for added, previous, count in changes:
        if source.count(added) != count:
            raise ValueError("Invitation readback metadata inverse differs")
        source = source.replace(added, previous)
    if hashlib.sha256(source).hexdigest() != METADATA_SCOPE_SHA:
        raise ValueError("Invitation readback metadata PR192 preimage differs")
    return source


def invitation_readback_present(root, branch, paths):
    return (branch == INVITATION_READBACK_BRANCH
            or bool(paths and paths & INVITATION_READBACK_ADDITIONS)
            or any((root / name).exists() or (root / name).is_symlink()
                   for name in INVITATION_READBACK_ADDITIONS))


def invitation_readback_metadata_sources(root):
    packet = METADATA_PACKET | {"scripts/check_bootstrap.py", INVITATION_READBACK_WRAPPER, V7_HELPER}
    if not all(safe(root, name) for name in packet):
        raise ValueError("Invitation readback metadata packet missing or unsafe")
    strip_metadata_bootstrap((root / "scripts/check_bootstrap.py").read_bytes())
    wrapper = strip_invitation_readback_wrapper((root / INVITATION_READBACK_WRAPPER).read_bytes())
    strip_metadata_recovered(wrapper)
    source = (root / METADATA_SCOPE_HELPER).read_bytes()
    if hashlib.sha256(source).hexdigest() != INVITATION_READBACK_METADATA_SHA:
        raise ValueError("Invitation readback metadata helper bytes differ")
    strip_invitation_readback_metadata(source)
    if hashlib.sha256((root / V7_HELPER).read_bytes()).hexdigest() != V7_HELPER_SHA:
        raise ValueError("Original v7 scope helper bytes differ")
    key = str(root.resolve())
    metadata_key = (key, INVITATION_READBACK_METADATA_SHA)
    if metadata_key not in _metadata_modules:
        _metadata_modules[metadata_key] = __import__("runpy").run_path(root / METADATA_SCOPE_HELPER)
    if key not in _v7_modules:
        _v7_modules[key] = __import__("runpy").run_path(root / V7_HELPER)
    return _metadata_modules[metadata_key], _v7_modules[key]


def invitation_readback_sources(root):
    metadata, old = invitation_readback_metadata_sources(root)
    if not all(safe(root, name) for name in INVITATION_READBACK_ADDITIONS):
        raise ValueError("Incomplete or unsafe invitation readback packet")
    helper = root / INVITATION_READBACK_HELPER
    if hashlib.sha256(helper.read_bytes()).hexdigest() != INVITATION_READBACK_HELPER_SHA:
        raise ValueError("Invitation readback helper bytes differ")
    key = str(root.resolve())
    if key not in _invitation_readback_modules:
        _invitation_readback_modules[key] = __import__("runpy").run_path(helper)
    return _invitation_readback_modules[key], metadata, old


def invitation_readback_context(root):
    readback, metadata, old = invitation_readback_sources(root)
    state = readback["amendment_state"](root, metadata, old["raw"])
    inverses = {
        INVITATION_READBACK_WRAPPER: strip_invitation_readback_wrapper,
        METADATA_SCOPE_HELPER: strip_invitation_readback_metadata,
    }
    return readback, state, readback["metadata_view"](metadata, state, inverses), old


def metadata_module(root):
    if invitation_readback_present(root, None, None):
        if not (root / ".git").exists():
            # Older static source checks copy the tracked tree without Git.
            # Keep their original inventory and no-ref metadata behaviour.
            _, metadata, old = invitation_readback_sources(root)
        else:
            _, _, metadata, old = invitation_readback_context(root)
        return metadata, old

    helper = root / METADATA_SCOPE_HELPER
    wrapper = root / INVITATION_READBACK_WRAPPER
    has_readback_marker = (
        safe(root, INVITATION_READBACK_WRAPPER)
        and INVITATION_READBACK_MARKER in wrapper.read_bytes()
    )
    amended_metadata = (
        safe(root, METADATA_SCOPE_HELPER)
        and hashlib.sha256(helper.read_bytes()).hexdigest() == INVITATION_READBACK_METADATA_SHA
    )
    if not (has_readback_marker or amended_metadata):
        return _pre_readback_metadata_module(root)
    metadata, old = invitation_readback_metadata_sources(root)
    # The original PR192 tests build an earlier five-file issuance from
    # current sources and omit later packet files. Keep the original
    # matcher's exact-byte behaviour in those historical Git contexts.
    if not (root / ".git").exists() or not metadata["approved_base"](root):
        raise ValueError("Incomplete invitation readback has no historical scope")
    for revision in ("HEAD", metadata["MAIN"]):
        status = subprocess.run(
            ["git", "--no-replace-objects", "-C", str(root), "merge-base", "--is-ancestor",
             INVITATION_READBACK_BASE, revision], stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, timeout=10,
        )
        if status.returncode == 0:
            raise ValueError("Incomplete invitation readback on or after actual PR192")
    return metadata, old


def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    if not invitation_readback_present(root, branch, paths):
        return _pre_readback_stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths)
    if not (root / ".git").exists():
        live_branches = {INVITATION_READBACK_BRANCH, METADATA_PRODUCT_BRANCH, METADATA_ISSUANCE_BRANCH}
        scope = INVITATION_READBACK_ADDITIONS | {INVITATION_READBACK_WRAPPER, METADATA_SCOPE_HELPER}
        if branch in live_branches or paths and paths & scope:
            return (), ["Native invitation release readback packet or exact authority differs"]
        return _pre_readback_stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths)
    authorities, faults = _pre_metadata_stage_authorities(
        root, catalog, schema_errors, task_errors, identity, branch, paths,
    )
    try:
        readback, state, metadata, old = invitation_readback_context(root)
        scope = readback["SCOPE"]
        candidate = branch == INVITATION_READBACK_BRANCH
        if candidate:
            if identity != readback["ISSUE"] or paths != scope or state[1] is not None:
                raise ValueError("Invitation readback candidate identity or scope differs")
        elif paths and paths & readback["ADDITIONS"]:
            raise ValueError("New invitation readback files require their exact governance branch")
        selected, errors = metadata["bind"](
            root, old, catalog, schema_errors, task_errors, identity, branch, None if candidate else paths,
        )
        if branch == METADATA_PRODUCT_BRANCH and selected and not errors:
            if faults.count(metadata["UNISSUED"]) != 1:
                raise ValueError("Original v7 metadata denial differs")
            faults = [fault for fault in faults if fault != metadata["UNISSUED"]]
        if candidate and selected and not errors:
            authority = readback["issuance_authority"](selected[0][0])
            selected += ((authority, scope),)
        return authorities + selected, faults + errors
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        return authorities, faults + ["Native invitation release readback packet or exact authority differs"]


def released_invitation_browser_witness(root, checker, context, overlap, candidate, readback,
                                        invitation, prior):
    browser, original, raw = browser_context_module(root)
    canonical = "scripts/check_bootstrap.py"
    projections = {
        INVITATION_READBACK_WRAPPER: (METADATA_ISSUANCE_MARKER, strip_metadata_recovered),
        canonical: (METADATA_BOOT_HOOK.encode(), strip_metadata_bootstrap),
    }

    def projected_raw(origin, name):
        current = raw(origin, name)
        return projections[name][1](current) if name in projections else current

    def matches(origin, selected, commit, read):
        for name in selected & projections.keys():
            current = original["git"](origin, "show", commit + ":" + name)
            mode = original["git"](origin, "ls-tree", commit, "--", name).split(b" ", 1)[0]
            marker, inverse = projections[name]
            if marker in current:
                current = inverse(current)
            if mode != b"100644" or current != read(origin, name):
                return False
        return original["matches"](origin, selected - projections.keys(), commit, read)

    protected = original["protected_snapshot"](root, V3).keys()
    historical = readback["historical_with_invitation"](V3, invitation["P"], prior, protected)
    return browser["qualified"](
        root, dict(original, matches=matches), projected_raw, historical, checker, context, overlap, candidate,
    )


def qualified_paths(root, checker, identity, active_branch, paths, overlap, candidate):
    if not invitation_readback_present(root, active_branch, paths):
        return _pre_readback_qualified_paths(root, checker, identity, active_branch, paths, overlap, candidate)
    try:
        readback, state, metadata, old = invitation_readback_context(root)
        if not v3_safe(root) or not metadata["released_issuance"](root, old["raw"]):
            return set()
        context = (identity, active_branch, paths)
        modules, faults = finite_modules(root)
        invitation = next((module for module in modules if module["KEY"] == "184"), None)
        if faults or invitation is None:
            return set()
        prior = readback["invitation_release_before"](root, metadata, state, invitation, old["raw"])
        if prior is None:
            witness = metadata_browser_witness(root, checker, context, overlap, candidate, metadata, old)
        else:
            witness = released_invitation_browser_witness(
                root, checker, context, overlap, candidate, readback, invitation, prior,
            )
        if witness != set(overlap):
            return set()
        return witness | metadata["metadata_successor"](root, checker, context, old)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError, RecursionError):
        return set()

# APBRA-160 issue 193 documentation registration. Keep the PR194 prefix exact.
REPORT_DOCS_MARKER = b"\n# APBRA-160 issue 193 documentation registration. Keep the PR194 prefix exact.\n"
REPORT_DOCS_ANCHOR = "a15e393a4c8dc789d210c905dd885a0a6c650e84"
REPORT_DOCS_ANCHOR_TREE = "0ff18a113dccc4a21c23c89748ab14519b287ba8"
REPORT_DOCS_WRAPPER_SHA = "3a641ba3480c9c57cb5fcb2d023b57bbed6b3cd5aa20fd3ec6286460ad702f26"
REPORT_DOCS_ISSUE = "APBRA-160"
REPORT_DOCS_BRANCH = "agent/APBRA-DOCS/APBRA-160-foundry-report-delivery-docs"
REPORT_DOCS_REGISTRATION_BRANCH = "agent/APBRA-DEVOPS/APBRA-160-foundry-report-delivery-docs-registration"
REPORT_DOCS_BRANCHES = frozenset({REPORT_DOCS_BRANCH, REPORT_DOCS_REGISTRATION_BRANCH})
REPORT_DOCS_TASK = "tasks/APBRA-160-foundry-report-documentation-20261125.json"
REPORT_DOCS_SOURCE = "docs/source-register-apbra160-foundry-report-documentation.json"
REPORT_DOCS_TEST = "tests/bootstrap/test_foundry_report_documentation_scope.py"
REPORT_DOCS_ADDITIONS = frozenset({REPORT_DOCS_TASK, REPORT_DOCS_SOURCE, REPORT_DOCS_TEST})
REPORT_DOCS_REGISTRATION = REPORT_DOCS_ADDITIONS | {INVITATION_READBACK_WRAPPER}
REPORT_DOCS_PATHS = frozenset({
    "AI-RAG-SPEC.md", "ARCHITECTURE.md", "MVP-ACCEPTANCE-CRITERIA.md",
    "POWERBI-GENERATION-SPEC.md", "README.md", "REQUIREMENTS.md",
    "docs/decisions/implementation-baseline.md", "docs/engineering/codex-handoff.md",
})
REPORT_DOCS_METADATA_BLOBS = (
    b"100644 blob e7e37f77f98323c090dfa5f8feda7d74d74df460\tapps/api/src/apbra_api/foundry_owner_metadata.py\x00"
    b"100644 blob 410620efbdf2f25fe8c97fd1f78d643d3c206a16\tapps/api/tests/test_foundry_owner_metadata.py\x00"
)
import os


DOCS_CORRECTION_BASE = "3b5ca7a840b40bdcb3571a1e4aca4809bcd33256"
DOCS_CORRECTION_BRANCH = "agent/APBRA-DEVOPS/APBRA-160-issue193-checkout-correction"
DOCS_CORRECTION_PATHS = frozenset({INVITATION_READBACK_WRAPPER, REPORT_DOCS_TEST})
DOCS_CORRECTION_WRAPPER_SHA = "0c062e8cfd73c26b650748fe5e8e0a667683a6104ef54687563f36cbc377ad60"
DOCS_CORRECTION_TEST_SHA = "c165a7d7cbdaa538f6404329353287bc6de5600dbfd401edae336505d1cc2bb7"
DOCS_ORIGINAL_DIGESTS = {
    INVITATION_READBACK_WRAPPER: "8579cfa859587f34b0e7fe1d82bfadb2e1cdf2ba12fb740462129a8d66debc20",
    REPORT_DOCS_TEST: "9ffafe1af9e8ae2f9b5d00253c7f55863689bc15a2522df7e028429c5a39499b",
}


_report_docs_previous_branch = issued_v7_branch
_report_docs_previous_authorities = stage_authorities
_report_docs_previous_readback = invitation_readback_context


def issued_v7_branch(branch):
    return branch == DOCS_CORRECTION_BRANCH or branch in REPORT_DOCS_BRANCHES or _report_docs_previous_branch(branch)


def strip_report_docs_wrapper(source):
    if source.count(REPORT_DOCS_MARKER) != 1:
        raise ValueError("Documentation registration marker is missing or duplicate")
    prefix = source.split(REPORT_DOCS_MARKER, 1)[0]
    if hashlib.sha256(prefix).hexdigest() != REPORT_DOCS_WRAPPER_SHA:
        raise ValueError("Documentation registration altered the PR194 wrapper")
    return prefix


def report_docs_packet_present(root):
    return any((root / path).exists() or (root / path).is_symlink()
               for path in REPORT_DOCS_ADDITIONS)


def report_docs_packet(root):
    if not all(safe(root, path) for path in REPORT_DOCS_REGISTRATION):
        raise ValueError("Incomplete or unsafe documentation registration packet")
    strip_report_docs_wrapper((root / INVITATION_READBACK_WRAPPER).read_bytes())
    sources = (root / REPORT_DOCS_SOURCE).read_bytes()
    task = (root / REPORT_DOCS_TASK).read_bytes()
    if (
        hashlib.sha256(sources).hexdigest() != "70326567649ec96191a88aa704c5a030a5ae69e0b5cae668dcb304ef517a53aa"
        or hashlib.sha256(task).hexdigest() != "16d803dce1f497884d42a488c6ed51ba129fa6344656ff88eca4e03fe3db3705"
    ):
        raise ValueError("Exact documentation task or source pin differs")
    source = json.loads(sources)
    historical = source["historical_source_register"]
    if (
        historical != "docs/source-register.json" or not safe(root, historical)
        or hashlib.sha256((root / historical).read_bytes()).hexdigest() != source["historical_source_register_sha256"]
    ):
        raise ValueError("Historical source register differs")
    return json.loads(task), source


def report_docs_registration_base(root, readback, metadata, base):
    if base == REPORT_DOCS_ANCHOR:
        return True
    parents = readback["parents"](root, metadata["git"], base)
    return (
        len(parents) == 2 and parents[0] == REPORT_DOCS_ANCHOR
        and metadata["owner_merge"](root, base, METADATA_PRODUCT_BRANCH, metadata["PRODUCT_PATHS"])
        and readback["entries"](root, metadata, base, metadata["PRODUCT_PATHS"]) == REPORT_DOCS_METADATA_BLOBS
    )


def docs_checkout_candidate(root, readback, metadata, raw, main, branch, paths):
    """Distinguish a named direct child from the CI checkout of that same child."""
    git = metadata["git"]
    attached = git(root, "branch", "--show-current").decode().strip()
    parents = readback["parents"](root, git, "HEAD")
    reported = os.environ.get("GITHUB_HEAD_REF")
    if attached:
        if attached != branch or parents != [main]:
            return False
        if reported and (reported != branch or os.environ.get("GITHUB_BASE_REF") != "main"):
            return False
    elif (
        len(parents) != 2 or reported != branch or os.environ.get("GITHUB_BASE_REF") != "main"
        or os.environ.get("PR_HEAD_SHA") != parents[1]
    ):
        return False
    return metadata["candidate_head"](root, main, paths, raw)


def original_docs_file(root, metadata, path):
    original = metadata["git"](root, "show", DOCS_CORRECTION_BASE + ":" + path)
    if hashlib.sha256(original).hexdigest() != DOCS_ORIGINAL_DIGESTS[path]:
        raise ValueError("PR196 original governance source differs")
    return original


def docs_correction_state(root, readback, metadata, raw, main):
    """Verify the independent two-file change against the real PR196 merge."""
    actual = {path: raw(root, path) for path in DOCS_CORRECTION_PATHS}
    if any((root / path).stat().st_mode & 0o111 for path in actual):
        raise ValueError("Issue 193 governance sources must remain regular 100644 files")
    release = readback["first_touch"](root, metadata, DOCS_CORRECTION_BASE, main, DOCS_CORRECTION_PATHS)
    if not release and all(hashlib.sha256(data).hexdigest() == DOCS_ORIGINAL_DIGESTS[path]
                           for path, data in actual.items()):
        return False
    # Normalize only the checksum value in its one declaration. This binds the
    # complete checker and the test digest without a circular source checksum.
    source = actual[INVITATION_READBACK_WRAPPER]
    declaration = ('DOCS_CORRECTION_WRAPPER_SHA = "' + DOCS_CORRECTION_WRAPPER_SHA + '"').encode()
    template = declaration.replace(DOCS_CORRECTION_WRAPPER_SHA.encode(), b"0" * 64)
    if (
        source.count(declaration) != 1
        or hashlib.sha256(source.replace(declaration, template)).hexdigest() != DOCS_CORRECTION_WRAPPER_SHA
        or hashlib.sha256(actual[REPORT_DOCS_TEST]).hexdigest() != DOCS_CORRECTION_TEST_SHA
    ):
        raise ValueError("Exact issue 193 correction sources differ")
    if not release:
        if main != DOCS_CORRECTION_BASE or not docs_checkout_candidate(
            root, readback, metadata, raw, main, DOCS_CORRECTION_BRANCH, DOCS_CORRECTION_PATHS
        ):
            raise ValueError("Issue 193 correction requires its clean direct or hosted candidate on PR196")
    elif (
        readback["parents"](root, metadata["git"], release)[0] != DOCS_CORRECTION_BASE
        or not metadata["owner_merge"](root, release, DOCS_CORRECTION_BRANCH, DOCS_CORRECTION_PATHS)
        or not metadata["ancestor"](root, release, "HEAD")
        or not all(metadata["matches_commit"](root, DOCS_CORRECTION_PATHS, commit, raw)
                   for commit in (release, main, "HEAD"))
    ):
        raise ValueError("Issue 193 correction release or continued two-file packet differs")
    return True


def report_docs_registration_state(root, readback, metadata, raw):
    """Verify the exact registration commit or its ordinary release from trusted main."""
    readback["require_checkout"](root, metadata)
    ref, ancestor = metadata["ref"], metadata["ancestor"]
    main = ref(root, metadata["MAIN"])
    if (
        ref(root, REPORT_DOCS_ANCHOR + "^{tree}") != REPORT_DOCS_ANCHOR_TREE
        or not all(ancestor(root, REPORT_DOCS_ANCHOR, target) for target in (main, "HEAD"))
    ):
        raise ValueError("Documentation registration requires the actual PR194 anchor")
    release = readback["first_touch"](root, metadata, REPORT_DOCS_ANCHOR, main, REPORT_DOCS_REGISTRATION)
    if release is None:
        if (
            report_docs_registration_base(root, readback, metadata, main)
            and readback["actual_branch"](root, metadata, REPORT_DOCS_REGISTRATION_BRANCH)
            and metadata["candidate_head"](root, main, REPORT_DOCS_REGISTRATION, raw)
        ):
            return main, None, False
        raise ValueError("Documentation registration requires its exact four-file candidate on allowed main")
    corrected = release == DOCS_CORRECTION_BASE and docs_correction_state(root, readback, metadata, raw, main)

    def registration_matches(commit):
        def read(origin, path):
            if corrected and commit == DOCS_CORRECTION_BASE and path in DOCS_CORRECTION_PATHS:
                return original_docs_file(origin, metadata, path)
            return raw(origin, path)

        return metadata["matches_commit"](root, REPORT_DOCS_REGISTRATION, commit, read)

    parents = readback["parents"](root, metadata["git"], release)
    if (
        len(parents) != 2 or not report_docs_registration_base(root, readback, metadata, parents[0])
        or not metadata["owner_merge"](root, release, REPORT_DOCS_REGISTRATION_BRANCH, REPORT_DOCS_REGISTRATION)
        or not ancestor(root, release, "HEAD")
        or not all(registration_matches(commit) for commit in (release, main, "HEAD"))
    ):
        raise ValueError("Documentation registration requires an ordinary release with its exact packet")
    return main, release, corrected


def invitation_readback_context(root):
    if not report_docs_packet_present(root):
        return _report_docs_previous_readback(root)

    readback, metadata, old = invitation_readback_sources(root)
    raw = old["raw"]
    main, release, corrected = report_docs_registration_state(root, readback, metadata, raw)

    def matches(origin, paths, revision, read):
        commit = metadata["ref"](origin, revision)
        if corrected and commit == DOCS_CORRECTION_BASE and paths in (readback["SCOPE"], metadata["ISSUANCE_PATHS"]):
            def pr196_read(checkout, path):
                if path == INVITATION_READBACK_WRAPPER:
                    return original_docs_file(checkout, metadata, path)
                return read(checkout, path)

            return metadata["matches_commit"](origin, paths, commit, pr196_read)
        prior_readback = paths == readback["SCOPE"] and commit == REPORT_DOCS_ANCHOR
        prospective_main = (
            release is None and commit == main
            and paths in (readback["SCOPE"], metadata["ISSUANCE_PATHS"])
        )
        # Compare the original packets against PR194 and against the still
        # unamended protected main only when the doc registration is prospective.
        if not (prior_readback or prospective_main):
            return metadata["matches_commit"](origin, paths, commit, read)
        if metadata["ref"](origin, metadata["MAIN"]) != main:
            return False

        def previous_raw(checkout, path):
            source = read(checkout, path)
            return strip_report_docs_wrapper(source) if path == INVITATION_READBACK_WRAPPER else source

        return metadata["matches_commit"](origin, paths, commit, previous_raw)

    readback_metadata = dict(metadata, matches_commit=matches)
    state = readback["amendment_state"](root, readback_metadata, raw)
    inverses = {
        INVITATION_READBACK_WRAPPER: lambda source: strip_invitation_readback_wrapper(strip_report_docs_wrapper(source)),
        METADATA_SCOPE_HELPER: strip_invitation_readback_metadata,
    }
    return readback, state, readback["metadata_view"](readback_metadata, state, inverses), old


def report_docs_markdown_matches(root, metadata, commit, source, expected, *, raw=None):
    git = metadata["git"]
    for path in sorted(REPORT_DOCS_PATHS):
        mode = git(root, "ls-tree", commit, "--", path).split(b" ", 1)[0]
        blob = git(root, "show", commit + ":" + path)
        if mode != b"100644" or hashlib.sha256(blob).hexdigest() != source["approved_markdown"][path][expected]:
            return False
        if raw is not None and (raw(root, path) != blob or (root / path).stat().st_mode & 0o111):
            return False
    return True


def report_docs_current_markdown(root, metadata, raw, main, source, expected):
    head = metadata["ref"](root, "HEAD")
    return (
        (head == main or report_docs_markdown_matches(root, metadata, main, source, expected))
        and report_docs_markdown_matches(root, metadata, head, source, expected, raw=raw)
    )


def report_docs_product_authority(root, readback, metadata, raw, source, main, registration, branch, corrected):
    if not registration:
        return False

    recent = readback["first_touch"](root, metadata, registration, main, REPORT_DOCS_PATHS)
    if recent:
        parents = readback["parents"](root, metadata["git"], recent)
        if (
            len(parents) != 2
            or not metadata["owner_merge"](root, recent, REPORT_DOCS_BRANCH, REPORT_DOCS_PATHS)
            or not metadata["ancestor"](root, recent, "HEAD")
            or not report_docs_markdown_matches(root, metadata, parents[0], source, "preimage_sha256")
            or not report_docs_markdown_matches(root, metadata, recent, source, "approved_sha256")
            or not report_docs_current_markdown(root, metadata, raw, main, source, "approved_sha256")
        ):
            raise ValueError("Effective issue 193 documentation merge or continued approved bytes differ")
        return False

    if branch != REPORT_DOCS_BRANCH and report_docs_current_markdown(
        root, metadata, raw, main, source, "preimage_sha256"
    ):
        return False
    if corrected:
        admitted = docs_checkout_candidate(root, readback, metadata, raw, main, REPORT_DOCS_BRANCH, REPORT_DOCS_PATHS)
    else:
        admitted = (
            readback["actual_branch"](root, metadata, REPORT_DOCS_BRANCH)
            and metadata["candidate_head"](root, main, REPORT_DOCS_PATHS, raw)
        )
    admitted = (
        admitted and report_docs_markdown_matches(root, metadata, main, source, "preimage_sha256")
        and report_docs_markdown_matches(root, metadata, "HEAD", source, "approved_sha256", raw=raw)
    )
    if branch != REPORT_DOCS_BRANCH:
        if not (corrected and admitted):
            raise ValueError("Registered issue 193 preimages must remain exact before the documentation release")
        # The actual checkout has proved the approved eight outputs. A query
        # about a historical branch receives only its normal historical scope.
        return False
    return admitted


def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    authorities, faults = _report_docs_previous_authorities(
        root, catalog, schema_errors, task_errors, identity, branch, paths,
    )
    if branch != DOCS_CORRECTION_BRANCH and branch not in REPORT_DOCS_BRANCHES and not report_docs_packet_present(root):
        return authorities, faults

    try:
        task, source = report_docs_packet(root)
        schema = json.loads((root / "contracts/engineering/task-contract.schema.json").read_bytes())
        if schema_errors(schema, task) or task_errors(task, catalog, source):
            raise ValueError("Issue 193 documentation task contract is invalid")
        registration = dict(
            task, assigned_agent="APBRA-DEVOPS", branch=REPORT_DOCS_REGISTRATION_BRANCH,
            execution_id="APBRA-160-20261125-DOCS-193-REG-01",
            allowed_paths=sorted(REPORT_DOCS_REGISTRATION),
            restricted_paths=["apps/**", ".github/**", "infra/**", ".env*", "local-data/**"],
            task_mode="SPECIFICATION", readiness="READY_FOR_SPECIFICATION",
        )
        if not (root / ".git").exists():
            # Historical source-only fixtures can inventory the exact packet.
            # Effective branch authority always requires a physical Git checkout.
            if branch == DOCS_CORRECTION_BRANCH or branch in REPORT_DOCS_BRANCHES or paths and paths & REPORT_DOCS_ADDITIONS:
                raise ValueError("Documentation authority requires its own Git checkout")
            return authorities + ((registration, REPORT_DOCS_REGISTRATION),), faults

        readback, metadata, old = invitation_readback_sources(root)
        main, release, corrected = report_docs_registration_state(root, readback, metadata, old["raw"])
        if branch == DOCS_CORRECTION_BRANCH:
            if not (
                corrected and main == DOCS_CORRECTION_BASE and identity == REPORT_DOCS_ISSUE
                and paths == DOCS_CORRECTION_PATHS
                and report_docs_current_markdown(root, metadata, old["raw"], main, source, "preimage_sha256")
            ):
                raise ValueError("Issue 193 correction requires its exact candidate, identity and two paths")
            amendment = dict(registration, branch=DOCS_CORRECTION_BRANCH, base_commit=main,
                             execution_id="APBRA-160-20261126-ISSUE193-CONTEXT",
                             allowed_paths=sorted(DOCS_CORRECTION_PATHS))
            return authorities + ((registration, REPORT_DOCS_REGISTRATION), (amendment, DOCS_CORRECTION_PATHS)), faults
        if branch == REPORT_DOCS_REGISTRATION_BRANCH:
            if (
                identity != REPORT_DOCS_ISSUE or paths != REPORT_DOCS_REGISTRATION or release is not None
                or not report_docs_markdown_matches(root, metadata, main, source, "preimage_sha256")
            ):
                raise ValueError("Issue 193 registration requires its exact branch, scope and eight preimages")
            return authorities + ((dict(registration, base_commit=main), REPORT_DOCS_REGISTRATION),), faults

        if paths and paths & REPORT_DOCS_REGISTRATION:
            raise ValueError("Issue 193 registration paths require their separate branch")
        authorities += ((registration, REPORT_DOCS_REGISTRATION),)
        product_admitted = report_docs_product_authority(
            root, readback, metadata, old["raw"], source, main, release, branch, corrected,
        )
        if branch == REPORT_DOCS_BRANCH:
            if identity != REPORT_DOCS_ISSUE or paths != REPORT_DOCS_PATHS or not product_admitted:
                raise ValueError("Issue 193 requires a released registration and exact approved documentation bytes")
            authorities += ((dict(task, base_commit=main), REPORT_DOCS_PATHS),)
        return authorities, faults
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        return authorities, faults + ["APBRA-160 issue 193 documentation scope denied: " + str(error)]

# APBRA-160 isolated v10 transport registration after the exact PR198 release.
V10_BASE = "c0952cfcd30aa4ef05b0d2eb96ddf8374febd9d0"
V10_BASE_TREE = "665cc5652e5e8adb2df66b66b0a00310fbedb399"
V10_REGISTRATION_BRANCH = "agent/APBRA-DEVOPS/APBRA-160-foundry-v10-transport-registration"
V10_PRODUCT_BRANCH = "agent/APBRA-DEV-BE/APBRA-160-foundry-v10-report-transport"
V10_ADR = "docs/decisions/foundry-v10-report-transport.md"
V10_SOURCE = "docs/source-register-apbra160-v10-report-transport.json"
V10_TASK = "tasks/APBRA-160-foundry-v10-report-transport-20261126.json"
V10_ADDITIONS = frozenset({V10_ADR, V10_SOURCE, V10_TASK})
V10_REGISTRATION = V10_ADDITIONS | DOCS_CORRECTION_PATHS
V10_RESERVED = frozenset({
    "apps/api/src/apbra_api/foundry_v10_report_transport.py",
    "apps/api/tests/test_foundry_v10_report_transport.py",
})
V10_PACKET_PINS = {
    V10_ADR: "912915e273b20f609552ca3a168cc2adc1b5e760d52468ebaacf415a12f186d6",
    V10_SOURCE: "72a9d06e2fbf97e51b24c8ec691f2c1da0852f0698de4e1511675218101a2aa0",
    V10_TASK: "02c07d305bf069c5149fb0154fa100e08f213b828c8b5cec8af862e9435ff630",
    REPORT_DOCS_TEST: "b2894f28867914ba29f337c5b31e1f7ad089046268364347a528abb44a9acda9",
}
V10_WRAPPER_SHA = "5af26d0c60afaed49a643bc4d4104c3e1dec08698eb33a0c9e30d3b688be68d2"
_v10_previous_branch = issued_v7_branch
_v10_previous_stage = stage_authorities
_v10_previous_sources = invitation_readback_sources


def issued_v7_branch(branch):
    return branch in (V10_REGISTRATION_BRANCH, V10_PRODUCT_BRANCH) or _v10_previous_branch(branch)


def v10_packet_present(root):
    return any(os.path.lexists(root / path) for path in V10_ADDITIONS)


def v10_packet(root):
    if not all(safe(root, path) and not (root / path).stat().st_mode & 0o111
               for path in V10_REGISTRATION):
        raise ValueError("Incomplete or unsafe v10 registration packet")
    for path, expected in V10_PACKET_PINS.items():
        if hashlib.sha256((root / path).read_bytes()).hexdigest() != expected:
            raise ValueError("v10 registration source differs: " + path)
    source = (root / INVITATION_READBACK_WRAPPER).read_bytes()
    declaration = ('V10_WRAPPER_SHA = "' + V10_WRAPPER_SHA + '"').encode()
    normalized = declaration.replace(V10_WRAPPER_SHA.encode(), b"0" * 64)
    if (source.count(declaration) != 1
            or hashlib.sha256(source.replace(declaration, normalized)).hexdigest() != V10_WRAPPER_SHA):
        raise ValueError("v10 registration checker differs")
    if any(os.path.lexists(root / path) for path in V10_RESERVED):
        raise ValueError("v10 product execution has not been issued")


def v10_registration_state(root, readback, metadata, raw):
    """Prove the physical candidate or the ordinary registration on protected main."""
    v10_packet(root)
    readback["require_checkout"](root, metadata)
    ref, ancestor = metadata["ref"], metadata["ancestor"]
    main = ref(root, metadata["MAIN"])
    head = ref(root, "HEAD")
    if (ref(root, V10_BASE + "^{tree}") != V10_BASE_TREE
            or not all(ancestor(root, V10_BASE, revision) for revision in (main, head))):
        raise ValueError("v10 registration requires the actual PR198 base")
    # A reservation must hold in Git even when the working copy omits a path.
    for revision in {main, head}:
        if metadata["git"](root, "ls-tree", "-z", revision, "--", *sorted(V10_RESERVED)):
            raise ValueError("Unissued v10 transport path is present in the Git tree")
    if main == V10_BASE:
        if not docs_checkout_candidate(
            root, readback, metadata, raw, main, V10_REGISTRATION_BRANCH, V10_REGISTRATION
        ):
            raise ValueError("v10 registration requires its exact clean direct or hosted PR198 child")
        return main, head, None
    release = readback["first_touch"](root, metadata, V10_BASE, main, V10_REGISTRATION)
    if (not release or readback["parents"](root, metadata["git"], release)[0] != V10_BASE
            or not metadata["owner_merge"](root, release, V10_REGISTRATION_BRANCH, V10_REGISTRATION)
            or not ancestor(root, release, head)
            or readback["first_touch"](root, metadata, release, main, V10_REGISTRATION | V10_RESERVED)
            or not all(metadata["matches_commit"](root, V10_REGISTRATION, commit, raw)
                       for commit in (release, main, head))):
        raise ValueError("v10 registration requires its exact ordinary release and continued packet")
    return main, head, release


def invitation_readback_sources(root):
    readback, metadata, old = _v10_previous_sources(root)
    if not v10_packet_present(root) or not (root / ".git").exists():
        return readback, metadata, old

    main, head, release = v10_registration_state(root, readback, metadata, old["raw"])
    # The two changed PR197 files are restored only in the historical readers.
    # Each new byte and every relevant checkout tree entry has already been
    # verified above. Historical callers still run their original hash checks.
    preimages = {
        path: metadata["git"](root, "show", V10_BASE + ":" + path)
        for path in DOCS_CORRECTION_PATHS
    }

    def previous_raw(origin, path):
        if path in preimages:
            return preimages[path]
        return old["raw"](origin, path)

    def previous_matches(origin, paths, revision, read):
        overlap = paths & DOCS_CORRECTION_PATHS
        if overlap and metadata["ref"](origin, revision) in {main, head, release}:
            return (metadata["matches_commit"](origin, overlap, V10_BASE, read)
                    and metadata["matches_commit"](origin, paths - overlap, revision, read))
        return metadata["matches_commit"](origin, paths, revision, read)

    return readback, dict(metadata, matches_commit=previous_matches), dict(old, raw=previous_raw)


def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    selected = branch == V10_REGISTRATION_BRANCH
    if (not v10_packet_present(root) and not selected and branch != V10_PRODUCT_BRANCH
            and not (paths and paths & (V10_RESERVED | V10_ADDITIONS))):
        return _v10_previous_stage(root, catalog, schema_errors, task_errors, identity, branch, paths)
    try:
        v10_packet(root)
        task = json.loads((root / V10_TASK).read_bytes())
        source = json.loads((root / V10_SOURCE).read_bytes())
        schema = json.loads((root / "contracts/engineering/task-contract.schema.json").read_bytes())
        historical = source["historical_source_register"]
        if (historical != "docs/source-register.json" or not safe(root, historical)
                or hashlib.sha256((root / historical).read_bytes()).hexdigest()
                != source["historical_source_register_sha256"]
                or schema_errors(schema, task) or task_errors(task, catalog, source)
                or set(task["allowed_paths"]) != V10_REGISTRATION
                or set(source["reserved_product_paths"]) != V10_RESERVED
                or source["product_execution_issued"] is not False):
            raise ValueError("v10 registration task, source or reservation differs")
        if branch == V10_PRODUCT_BRANCH or paths and paths & V10_RESERVED:
            raise ValueError("v10 transport implementation requires a separately issued execution")
        if selected:
            if identity != REPORT_DOCS_ISSUE or paths != V10_REGISTRATION:
                raise ValueError("v10 registration requires APBRA-160 and its exact five paths")
        elif paths and paths & V10_REGISTRATION:
            raise ValueError("v10 registration files require their exact branch")
        if (root / ".git").exists():
            readback, metadata, old = _v10_previous_sources(root)
            _, _, release = v10_registration_state(root, readback, metadata, old["raw"])
            if selected and release is not None:
                raise ValueError("v10 registration has already been released")
        elif selected:
            raise ValueError("v10 registration requires a physical Git checkout")

        # Both the physical checkout and the five declared changes were proved.
        # The earlier registrations inventory their original files without being
        # asked to authorize a change to the two files shared across stages.
        authorities, faults = _v10_previous_stage(
            root, catalog, schema_errors, task_errors, identity, branch, None if selected else paths,
        )
        return authorities + ((task, V10_REGISTRATION),), faults
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        return (), ["APBRA-160 v10 transport registration denied: " + str(error)]

# APBRA-160 issue the reserved v10 transport on the verified PR199 merge.
V10_ISSUANCE_BASE = "7312873d998efa7b420115114ae2f43535123d2c"
V10_ISSUANCE_BASE_TREE = "daf30fa9363a73fe81cd81d2fbad212e7739f184"
V10_REGISTRATION_HEAD = "de0b8a1cf3c2719d00e8aa7dc907a220f1cf7e00"
V10_REGISTRATION_CHECKER_SHA = "8aa9200fd69dc8cb8e172e72185fa1b2fbd159a6a3277acb4959514402aeebd8"
V10_ISSUANCE_BRANCH = "agent/APBRA-DEVOPS/APBRA-160-foundry-v10-transport-issuance"
V10_ISSUANCE_TASK = "tasks/APBRA-160-foundry-v10-transport-issuance-20261126.json"
V10_ISSUANCE_TEST = "tests/bootstrap/test_foundry_v10_transport_issuance.py"
V10_ISSUANCE_PATHS = frozenset({INVITATION_READBACK_WRAPPER, V10_ISSUANCE_TASK, V10_ISSUANCE_TEST})
V10_ISSUANCE_TASK_SHA = "a0c41dfa67e42d5f32cd2094cc5446622ae37b538bd77407e36fae51a485fb2e"
V10_ISSUANCE_TEST_SHA = "efdae8a951d15f1016fed06077746f4d70e10f47aab94296d3b8914f15c66819"
V10_ISSUANCE_WRAPPER_SHA = "1aeb7b33d40675f812e6a01ad4756383040a509fdb252f68991f5cefc7203d36"
_v10_registration_packet = v10_packet
_v10_registration_state = v10_registration_state
_v10_registration_stage = stage_authorities
_v10_registration_branch = issued_v7_branch


def issued_v7_branch(branch):
    return branch == V10_ISSUANCE_BRANCH or _v10_registration_branch(branch)


def v10_issuance_present(root):
    return any(os.path.lexists(root / path) for path in (V10_ISSUANCE_TASK, V10_ISSUANCE_TEST))


def v10_packet(root):
    if not v10_issuance_present(root):
        return _v10_registration_packet(root)
    for path in V10_ISSUANCE_PATHS | V10_REGISTRATION:
        if not safe(root, path) or (root / path).stat().st_mode & 0o111:
            raise ValueError("Incomplete or unsafe v10 issuance source: " + path)
    pins = {**V10_PACKET_PINS, V10_ISSUANCE_TASK: V10_ISSUANCE_TASK_SHA,
            V10_ISSUANCE_TEST: V10_ISSUANCE_TEST_SHA}
    for path, expected in pins.items():
        if hashlib.sha256((root / path).read_bytes()).hexdigest() != expected:
            raise ValueError("v10 issuance source differs: " + path)
    checker = (root / INVITATION_READBACK_WRAPPER).read_bytes()
    boundary = b"\n# APBRA-160 issue the reserved v10 transport on the verified PR199 merge.\n"
    if (checker.count(boundary) != 1
            or hashlib.sha256(checker.partition(boundary)[0]).hexdigest() != V10_REGISTRATION_CHECKER_SHA):
        raise ValueError("Historical v10 registration checker differs")
    declaration = ('V10_ISSUANCE_WRAPPER_SHA = "' + V10_ISSUANCE_WRAPPER_SHA + '"').encode()
    normalized = declaration.replace(V10_ISSUANCE_WRAPPER_SHA.encode(), b"0" * 64)
    if (checker.count(declaration) != 1
            or hashlib.sha256(checker.replace(declaration, normalized)).hexdigest() != V10_ISSUANCE_WRAPPER_SHA):
        raise ValueError("v10 transport issuance checker differs")


def v10_working_product(root):
    present = {path for path in V10_RESERVED if os.path.lexists(root / path)}
    if present and (present != V10_RESERVED or not all(
            safe(root, path) and not (root / path).stat().st_mode & 0o111 for path in present)):
        raise ValueError("v10 transport requires both regular files")
    return bool(present)


def v10_issuance_state(root, readback, metadata, raw):
    """Prove the actual registration, issuance and product in their first-parent order."""
    readback["require_checkout"](root, metadata)
    git, ref = metadata["git"], metadata["ref"]
    main, head = ref(root, metadata["MAIN"]), ref(root, "HEAD")
    first_touch, parents = readback["first_touch"], readback["parents"]
    ancestor, owner_merge = metadata["ancestor"], metadata["owner_merge"]
    matches = metadata["matches_commit"]
    historical = (V10_REGISTRATION - {INVITATION_READBACK_WRAPPER}) | REPORT_DOCS_PATHS | metadata["PRODUCT_PATHS"]
    protected = historical | V10_ISSUANCE_PATHS | V10_RESERVED
    if (ref(root, V10_ISSUANCE_BASE + "^{tree}") != V10_ISSUANCE_BASE_TREE
            or parents(root, git, V10_ISSUANCE_BASE) != [V10_BASE, V10_REGISTRATION_HEAD]
            or not owner_merge(root, V10_ISSUANCE_BASE, V10_REGISTRATION_BRANCH, V10_REGISTRATION)
            or not ancestor(root, V10_ISSUANCE_BASE, main) or not ancestor(root, main, head)
            or first_touch(root, metadata, V10_BASE, main, protected) != V10_ISSUANCE_BASE
            or git(root, "ls-tree", "-z", V10_ISSUANCE_BASE, "--", *sorted(V10_RESERVED))):
        raise ValueError("v10 issuance requires the actual first ordinary PR199 release")
    # Verify the historical checker against the retained merge, then its four
    # companion files and the current working copies of the continued products.
    if (hashlib.sha256(git(root, "show", V10_ISSUANCE_BASE + ":" + INVITATION_READBACK_WRAPPER)).hexdigest()
            != V10_REGISTRATION_CHECKER_SHA):
        raise ValueError("Retained PR199 checker differs")
    if (not all(safe(root, path) and not (root / path).stat().st_mode & 0o111 for path in historical)
            or not matches(root, historical, V10_ISSUANCE_BASE, raw)
            or readback["entries"](root, metadata, head, historical)
            != readback["entries"](root, metadata, V10_ISSUANCE_BASE, historical)):
        raise ValueError("Continued documentation, metadata or registration entries differ")

    issuance = first_touch(root, metadata, V10_ISSUANCE_BASE, main, protected)
    working_product = v10_working_product(root)
    head_product = git(root, "ls-tree", "-z", head, "--", *sorted(V10_RESERVED))
    if issuance is None:
        if (main != V10_ISSUANCE_BASE or working_product or head_product
                or not docs_checkout_candidate(root, readback, metadata, raw, main,
                                               V10_ISSUANCE_BRANCH, V10_ISSUANCE_PATHS)):
            raise ValueError("v10 transport issuance requires its clean three-path PR199 child")
        return main, head, None, None, V10_ISSUANCE_BRANCH
    if (parents(root, git, issuance)[0] != V10_ISSUANCE_BASE
            or not owner_merge(root, issuance, V10_ISSUANCE_BRANCH, V10_ISSUANCE_PATHS)
            or not matches(root, V10_ISSUANCE_PATHS, issuance, raw)
            or readback["entries"](root, metadata, issuance, V10_ISSUANCE_PATHS)
            != readback["entries"](root, metadata, head, V10_ISSUANCE_PATHS)):
        raise ValueError("v10 transport requires its exact ordinary three-path issuance")

    product = first_touch(root, metadata, issuance, main, protected)
    if product is not None:
        if (not owner_merge(root, product, V10_PRODUCT_BRANCH, V10_RESERVED)
                or first_touch(root, metadata, product, main, protected)
                or not working_product or not matches(root, V10_RESERVED, product, raw)
                or readback["entries"](root, metadata, head, V10_RESERVED)
                != readback["entries"](root, metadata, product, V10_RESERVED)):
            raise ValueError("v10 transport product release or continued entries differ")
        return main, head, issuance, product, None
    if working_product or head_product:
        if (not working_product
                or not docs_checkout_candidate(root, readback, metadata, raw, main, V10_PRODUCT_BRANCH, V10_RESERVED)):
            raise ValueError("v10 transport requires its exact clean two-path candidate on issued main")
        return main, head, issuance, None, V10_PRODUCT_BRANCH
    return main, head, issuance, None, None


def v10_registration_state(root, readback, metadata, raw):
    if not v10_issuance_present(root):
        return _v10_registration_state(root, readback, metadata, raw)
    v10_packet(root)
    main, head, _, _, _ = v10_issuance_state(root, readback, metadata, raw)
    return main, head, V10_ISSUANCE_BASE


def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    new_paths = {V10_ISSUANCE_TASK, V10_ISSUANCE_TEST}
    if not v10_issuance_present(root):
        if branch == V10_ISSUANCE_BRANCH or paths and paths & new_paths:
            return (), ["APBRA-160 v10 transport issuance is absent"]
        return _v10_registration_stage(root, catalog, schema_errors, task_errors, identity, branch, paths)
    try:
        v10_packet(root)
        task = json.loads((root / V10_ISSUANCE_TASK).read_bytes())
        source = json.loads((root / V10_SOURCE).read_bytes())
        schema = json.loads((root / "contracts/engineering/task-contract.schema.json").read_bytes())
        if (schema_errors(schema, task) or task_errors(task, catalog, source)
                or task["task_id"] != REPORT_DOCS_ISSUE or task["branch"] != V10_PRODUCT_BRANCH
                or task["assigned_agent"] != "APBRA-DEV-BE" or task["base_commit"] != V10_ISSUANCE_BASE
                or task["execution_id"] != "APBRA-160-20261126-V10-REPORT-TRANSPORT"
                or task["task_mode"] != "IMPLEMENTATION" or task["readiness"] != "READY_FOR_IMPLEMENTATION"
                or task["owner_acceptance"] != "RECORDED" or set(task["allowed_paths"]) != V10_RESERVED):
            raise ValueError("v10 transport implementation contract differs")
        selected = branch in (V10_ISSUANCE_BRANCH, V10_PRODUCT_BRANCH)
        expected = V10_ISSUANCE_PATHS if branch == V10_ISSUANCE_BRANCH else V10_RESERVED
        if selected and (identity != REPORT_DOCS_ISSUE or paths != expected):
            raise ValueError("v10 transport requires its issued identity and exact path set")
        if not selected and paths and paths & (V10_ISSUANCE_PATHS | V10_RESERVED):
            raise ValueError("v10 transport paths require their exact issued branch")
        main, product, physical_branch = None, None, None
        source_inventory = False
        if os.path.lexists(root / ".git"):
            readback, metadata, old = _v10_previous_sources(root)
            main, _, _, product, physical_branch = v10_issuance_state(root, readback, metadata, old["raw"])
        else:
            # Historical static checks copy all tracked files without Git. Only
            # inventory the exact regular pair; these copies cannot select a stage.
            source_inventory = v10_working_product(root)
        if selected and physical_branch != branch:
            raise ValueError("v10 transport requires its actual clean issued Git checkout")
        # The earlier registration remains individually inventoried. Its own
        # five-path execution cannot be selected again after its release.
        authorities, faults = _v10_registration_stage(
            root, catalog, schema_errors, task_errors, identity, None if selected else branch,
            None if selected else paths,
        )
        registration = json.loads((root / V10_TASK).read_bytes())
        issuer = dict(registration, branch=V10_ISSUANCE_BRANCH, base_commit=V10_ISSUANCE_BASE,
                      execution_id="APBRA-160-20261126-V10-TRANSPORT-ISSUANCE",
                      allowed_paths=sorted(V10_ISSUANCE_PATHS))
        authorities += ((issuer, V10_ISSUANCE_PATHS),)
        if source_inventory:
            authorities += ((task, V10_RESERVED),)
        elif physical_branch == V10_PRODUCT_BRANCH or product:
            authorities += ((dict(task, base_commit=main), V10_RESERVED),)
        return authorities, faults
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        return (), ["APBRA-160 v10 transport issuance denied: " + str(error)]

# APBRA-160 issue the signed-in demo on the actual v10 transport release.
SIGNEDIN_BASE = "959f39a89911b05e278feedd0cdc8edd8e1d77d9"
SIGNEDIN_BASE_TREE = "5429c192037029c4c58661a3d49f2b79a712e2db"
SIGNEDIN_TRANSPORT_ISSUANCE = "bfb87010d2a4f7571069522ce57438a35f720391"
SIGNEDIN_TRANSPORT_HEAD = "5f4f082fb17358ed77d3c119d8f46ccd628ac179"
SIGNEDIN_PRIOR_CHECKER_SHA = "43c35665513434c9c20a89f3ab37fca71916ed91a8f7d897504e6dbedf3bd4e0"
SIGNEDIN_ISSUER = "agent/APBRA-DEVOPS/APBRA-160-foundry-v10-signed-in-demo-issuance"
SIGNEDIN_PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-foundry-v10-signed-in-demo"
SIGNEDIN_TASK = "tasks/APBRA-160-foundry-v10-signed-in-demo-20261126.json"
SIGNEDIN_TEST = "tests/bootstrap/test_foundry_v10_signed_in_demo_scope.py"
SIGNEDIN_PACKET = frozenset({INVITATION_READBACK_WRAPPER, SIGNEDIN_TASK, SIGNEDIN_TEST})
SIGNEDIN_NEW = frozenset({
    "apps/api/src/apbra_api/foundry_v10_demo_receiver.py",
    "apps/api/tests/test_foundry_v10_demo_receiver.py",
})
SIGNEDIN_PATHS = SIGNEDIN_NEW | {
    "apps/api/src/apbra_api/api.py",
    "apps/api/src/apbra_api/foundry_browser_handoff.py",
    "apps/api/src/apbra_api/foundry_memory_handoff.py",
    "apps/api/src/apbra_api/native_response_api.py",
    "apps/api/src/apbra_api/request_outputs.py",
    "apps/api/tests/test_native_response_integration.py",
    "apps/web/e2e/native-outputs.spec.ts",
    "apps/web/src/BusinessReportJourney.test.tsx",
    "apps/web/src/BusinessReportJourney.tsx",
    "apps/web/src/api.ts",
}
SIGNEDIN_INVITE_SHARED = frozenset({"apps/api/src/apbra_api/api.py", "apps/web/src/api.ts"})
SIGNEDIN_TASK_SHA = "c81c95e385ba9f5878746cb22ede4c0f53b19213178e7baef8b9be54c60562c7"
SIGNEDIN_TEST_SHA = "3c892820e95baae2e5fa794b0ee71dcc79f4089cda2689c76b44a9e2c2f1a830"
SIGNEDIN_CHECKER_SHA = "6d2d30d29aea998a3b9f48262053638c9ee2ae43c8c5681313b5900dee73863f"
_before_signedin_packet = v10_packet
_before_signedin_transport = v10_issuance_state
_before_signedin_context = invitation_readback_context
_before_signedin_browser = metadata_browser_witness
_before_signedin_stage = stage_authorities
_before_signedin_branch = issued_v7_branch


def signedin_present(root):
    return any(os.path.lexists(root / path) for path in (SIGNEDIN_TASK, SIGNEDIN_TEST))


def issued_v7_branch(branch):
    return branch in (SIGNEDIN_ISSUER, SIGNEDIN_PRODUCT) or _before_signedin_branch(branch)


def signedin_packet(root, checker_bytes=None):
    pins = {**V10_PACKET_PINS, V10_ISSUANCE_TASK: V10_ISSUANCE_TASK_SHA,
            V10_ISSUANCE_TEST: V10_ISSUANCE_TEST_SHA,
            SIGNEDIN_TASK: SIGNEDIN_TASK_SHA, SIGNEDIN_TEST: SIGNEDIN_TEST_SHA}
    if not all(safe(root, path) and not (root / path).stat().st_mode & 0o111
               for path in pins.keys() | {INVITATION_READBACK_WRAPPER}):
        raise ValueError("Unsafe or incomplete signed-in registration or predecessor")
    for path, expected in pins.items():
        if hashlib.sha256((root / path).read_bytes()).hexdigest() != expected:
            raise ValueError("Signed-in registration or predecessor bytes differ: " + path)
    checker = (root / INVITATION_READBACK_WRAPPER).read_bytes() if checker_bytes is None else checker_bytes
    marker = b"\n# APBRA-160 issue the signed-in demo on the actual v10 transport release.\n"
    declaration = ('SIGNEDIN_CHECKER_SHA = "' + SIGNEDIN_CHECKER_SHA + '"').encode()
    zero = declaration.replace(SIGNEDIN_CHECKER_SHA.encode(), b"0" * 64)
    if (checker.count(marker) != 1 or checker.count(declaration) != 1
            or hashlib.sha256(checker.partition(marker)[0]).hexdigest() != SIGNEDIN_PRIOR_CHECKER_SHA
            or hashlib.sha256(checker.replace(declaration, zero)).hexdigest() != SIGNEDIN_CHECKER_SHA):
        raise ValueError("Signed-in checker or original transport checker differs")


def v10_packet(root):
    if signedin_present(root):
        return signedin_packet(root)
    return _before_signedin_packet(root)


def signedin_invitation(root, reader, metadata, base, revision, paths, *, released):
    """The frozen 28-path branch may contribute the two shared preimages first."""
    git, ref = metadata["git"], metadata["ref"]
    parents = reader["parents"]
    delta = metadata["changed"]
    frozen = reader["FROZEN"]
    if released:
        pair = parents(root, git, revision)
        expected = "Merge pull request #185 from haseebulhaque/" + reader["INVITATION_BRANCH"]
        if (len(pair) != 2 or pair[0] != base
                or git(root, "show", "-s", "--format=%cn <%ce>%n%s", revision).decode().splitlines()
                != ["GitHub <noreply@github.com>", expected]):
            raise ValueError("Signed-in predecessor is not the original ordinary invitation merge")
        child = pair[1]
    else:
        branch = reader["INVITATION_BRANCH"]
        if not reader["actual_branch"](root, metadata, branch):
            raise ValueError("Invitation proposal requires its original branch")
        attached = git(root, "branch", "--show-current").decode().strip()
        child = revision if attached else os.environ.get("PR_HEAD_SHA", "")
        if (attached and (attached != branch or os.environ.get("PR_HEAD_SHA") not in (None, "", child))
                or not attached and parents(root, git, revision) != [base, child]
                or git(root, "status", "--porcelain", "--untracked-files=all", "-z")):
            raise ValueError("Invitation proposal checkout differs")
    if (ref(root, frozen + "^{tree}") != reader["FROZEN_TREE"]
            or parents(root, git, frozen) != [reader["FROZEN_PARENT"]]
            or parents(root, git, child) != [frozen, base]
            or ref(root, revision + "^{tree}") != ref(root, child + "^{tree}")
            or delta(root, base, revision) != paths
            or reader["entries"](root, metadata, revision, paths)
            != reader["entries"](root, metadata, frozen, paths)):
        raise ValueError("Invitation ancestry or its 28 frozen entries differ")


def signedin_state(root, readback, metadata, raw):
    """Prove the actual transport release and record only the first legitimate transitions."""
    readback["require_checkout"](root, metadata)
    git, ref, changed = metadata["git"], metadata["ref"], metadata["changed"]
    parents, entries = readback["parents"], readback["entries"]
    main, head = ref(root, metadata["MAIN"]), ref(root, "HEAD")
    if (ref(root, SIGNEDIN_BASE + "^{tree}") != SIGNEDIN_BASE_TREE
            or parents(root, git, SIGNEDIN_BASE) != [SIGNEDIN_TRANSPORT_ISSUANCE, SIGNEDIN_TRANSPORT_HEAD]
            or not metadata["owner_merge"](root, SIGNEDIN_BASE, V10_PRODUCT_BRANCH, V10_RESERVED)
            or not metadata["ancestor"](root, SIGNEDIN_BASE, main) or not metadata["ancestor"](root, main, head)):
        raise ValueError("Signed-in issuance requires the actual PR201 merge on protected main")
    invite_paths = changed(root, readback["FROZEN_PARENT"], readback["FROZEN"])
    if len(invite_paths) != 28 or invite_paths & SIGNEDIN_PATHS != SIGNEDIN_INVITE_SHARED:
        raise ValueError("Invitation source overlap differs")

    issuer = product = invitation = None
    for revision in git(root, "rev-list", "--first-parent", "--reverse", SIGNEDIN_BASE + ".." + main).decode().split():
        base = parents(root, git, revision)[0]
        delta = changed(root, base, revision)
        if delta & SIGNEDIN_PACKET:
            if (issuer or base != SIGNEDIN_BASE
                    or not metadata["owner_merge"](root, revision, SIGNEDIN_ISSUER, SIGNEDIN_PACKET)
                    or not metadata["matches_commit"](root, SIGNEDIN_PACKET, revision, raw)):
                raise ValueError("Signed-in issuance requires the original three-file ordinary release")
            issuer = revision
        if delta & (SIGNEDIN_PATHS | invite_paths):
            if delta == SIGNEDIN_PATHS and issuer and not product:
                if not metadata["owner_merge"](root, revision, SIGNEDIN_PRODUCT, SIGNEDIN_PATHS):
                    raise ValueError("Signed-in implementation requires its ordinary twelve-file release")
                product = revision
            elif delta == invite_paths and not invitation and not product:
                signedin_invitation(root, readback, metadata, base, revision, invite_paths, released=True)
                invitation = revision
            else:
                raise ValueError("Unissued change to signed-in or frozen invitation entries")

    physical = None
    delta = changed(root, main, head)
    if not issuer:
        if (main != SIGNEDIN_BASE or not docs_checkout_candidate(root, readback, metadata, raw, main,
                                                                SIGNEDIN_ISSUER, SIGNEDIN_PACKET)):
            raise ValueError("Signed-in issuance requires its exact clean three-file PR201 child")
        physical = SIGNEDIN_ISSUER
    elif (not metadata["matches_commit"](root, SIGNEDIN_PACKET, head, raw)
          or entries(root, metadata, issuer, SIGNEDIN_PACKET) != entries(root, metadata, head, SIGNEDIN_PACKET)):
        raise ValueError("Current signed-in issuer entries differ")

    if delta & (SIGNEDIN_PATHS | invite_paths):
        if delta == SIGNEDIN_PATHS and issuer and not product:
            if not docs_checkout_candidate(root, readback, metadata, raw, main, SIGNEDIN_PRODUCT, SIGNEDIN_PATHS):
                raise ValueError("Signed-in implementation requires its exact clean twelve-file candidate")
            physical = SIGNEDIN_PRODUCT
        elif delta == invite_paths and not invitation and not product:
            signedin_invitation(root, readback, metadata, main, head, invite_paths, released=False)
            if not metadata["matches_commit"](root, invite_paths, head, raw):
                raise ValueError("Physical invitation entries differ")
        else:
            raise ValueError("Checkout changes signed-in or invitation entries outside its issued scope")

    expected_existing = SIGNEDIN_PATHS if product or physical == SIGNEDIN_PRODUCT else SIGNEDIN_PATHS - SIGNEDIN_NEW
    if (not all(safe(root, path) and not (root / path).stat().st_mode & 0o111 for path in expected_existing)
            or not metadata["matches_commit"](root, expected_existing, head, raw)
            or any(os.path.lexists(root / path) for path in SIGNEDIN_PATHS - expected_existing)):
        raise ValueError("Working signed-in source differs from the authenticated Git entries")
    if product and entries(root, metadata, product, SIGNEDIN_PATHS) != entries(root, metadata, head, SIGNEDIN_PATHS):
        raise ValueError("Effective twelve-file product differs from its ordinary release")
    return main, head, issuer, product, physical


def v10_issuance_state(root, readback, metadata, raw):
    if not signedin_present(root):
        return _before_signedin_transport(root, readback, metadata, raw)
    v10_packet(root)
    main, head, issuer, _, _ = signedin_state(root, readback, metadata, raw)
    shared = {INVITATION_READBACK_WRAPPER}

    def previous_entries(checkout, sources, revision, paths):
        result = readback["entries"](checkout, sources, revision, paths)
        if paths == V10_ISSUANCE_PATHS and sources["ref"](checkout, revision) == head:
            current = readback["entries"](checkout, sources, revision, shared)
            before = readback["entries"](checkout, sources, SIGNEDIN_BASE, shared)
            if not current or result.count(current) != 1:
                raise ValueError("Actual transport checker entry differs")
            return result.replace(current, before, 1)
        return result

    def previous_touch(checkout, sources, lower, upper, paths):
        found = readback["first_touch"](checkout, sources, lower, upper, paths)
        if issuer and found == issuer and paths & SIGNEDIN_PACKET == shared:
            return readback["first_touch"](checkout, sources, issuer, upper, paths)
        return found

    def previous_raw(checkout, path):
        if path == INVITATION_READBACK_WRAPPER:
            return metadata["git"](checkout, "show", SIGNEDIN_BASE + ":" + path)
        return raw(checkout, path)

    return _before_signedin_transport(
        root, dict(readback, entries=previous_entries, first_touch=previous_touch), metadata, previous_raw,
    )


def signedin_product_parent(root):
    reader, metadata, original = _v10_previous_sources(root)
    main, _, _, product, physical = signedin_state(root, reader, metadata, original["raw"])
    if product:
        return reader["parents"](root, metadata["git"], product)[0], product
    return (main, None) if physical == SIGNEDIN_PRODUCT else (None, None)


def invitation_readback_context(root):
    readback, state, metadata, old = _before_signedin_context(root)
    if not signedin_present(root) or not all(safe(root, path) for path in SIGNEDIN_NEW):
        return readback, state, metadata, old
    before, released = signedin_product_parent(root)
    if not before:
        return readback, state, metadata, old

    def prior(checkout, sources, historical_state, invitation, raw):
        # The original reader still verifies the complete frozen invitation at
        # its release. Its two shared files have a separately proved successor.
        git, ref = sources["git"], sources["ref"]
        if invitation["P"] & SIGNEDIN_PATHS != SIGNEDIN_INVITE_SHARED:
            raise ValueError("Signed-in invitation intersection differs")

        def changed(origin, lower, upper):
            delta = sources["changed"](origin, lower, upper)
            if released and (lower, upper) == (before, released) and delta == SIGNEDIN_PATHS:
                return delta - SIGNEDIN_INVITE_SHARED
            return delta

        def historical_git(origin, *args):
            result = git(origin, *args)
            if (args[:2] == ("ls-tree", "-rz") and args[3:] == ("--", *sorted(invitation["P"]))
                    and ref(origin, args[2]) in {ref(origin, "HEAD"), ref(origin, sources["MAIN"])}
                    and ref(origin, args[2]) != before):
                for path in sorted(SIGNEDIN_INVITE_SHARED):
                    current = readback["entries"](origin, sources, args[2], {path})
                    earlier = readback["entries"](origin, sources, before, {path})
                    if not current or not earlier or result.count(current) != 1:
                        raise ValueError("Effective signed-in invitation entry differs")
                    result = result.replace(current, earlier, 1)
            return result

        return readback["invitation_release_before"](
            checkout, dict(sources, git=historical_git, changed=changed), historical_state, invitation, raw,
        )

    def historical(original, paths, parent, protected):
        project = readback["historical_with_invitation"]
        earlier = project(original, paths, parent, protected)
        return project(earlier, SIGNEDIN_PATHS - paths, before, protected)

    return dict(readback, invitation_release_before=prior, historical_with_invitation=historical), state, metadata, old


def metadata_browser_witness(root, checker, context, overlap, candidate, module, old):
    if not signedin_present(root) or not all(safe(root, path) for path in SIGNEDIN_NEW):
        return _before_signedin_browser(root, checker, context, overlap, candidate, module, old)
    before, _ = signedin_product_parent(root)
    if not before or not module["released_issuance"](root, old["raw"]):
        return set()
    readback, _, _, _ = _before_signedin_context(root)
    return released_invitation_browser_witness(
        root, checker, context, overlap, candidate, readback, {"P": SIGNEDIN_PATHS}, before,
    )


def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    selected = branch in (SIGNEDIN_ISSUER, SIGNEDIN_PRODUCT)
    additions = {SIGNEDIN_TASK, SIGNEDIN_TEST} | SIGNEDIN_NEW
    if not signedin_present(root):
        if selected or paths and paths & additions:
            return (), ["Signed-in demo issuance is absent"]
        return _before_signedin_stage(root, catalog, schema_errors, task_errors, identity, branch, paths)
    try:
        v10_packet(root)
        task = json.loads((root / SIGNEDIN_TASK).read_bytes())
        source = json.loads((root / V10_SOURCE).read_bytes())
        schema = json.loads((root / "contracts/engineering/task-contract.schema.json").read_bytes())
        if (schema_errors(schema, task) or task_errors(task, catalog, source)
                or task["task_id"] != REPORT_DOCS_ISSUE or task["branch"] != SIGNEDIN_PRODUCT
                or task["assigned_agent"] != "APBRA-DEVOPS" or task["base_commit"] != SIGNEDIN_BASE
                or task["execution_id"] != "APBRA-160-20261126-V10-SIGNED-IN-DEMO"
                or task["task_mode"] != "IMPLEMENTATION" or task["readiness"] != "READY_FOR_IMPLEMENTATION"
                or task["owner_acceptance"] != "RECORDED" or len(task["allowed_paths"]) != 12
                or set(task["allowed_paths"]) != SIGNEDIN_PATHS):
            raise ValueError("Signed-in demo implementation contract differs")
        expected = SIGNEDIN_PACKET if branch == SIGNEDIN_ISSUER else SIGNEDIN_PATHS
        if selected and (identity != REPORT_DOCS_ISSUE or paths != expected):
            raise ValueError("Signed-in demo requires its issued identity and exact path set")
        if not selected and paths and paths & additions:
            raise ValueError("Signed-in demo additions require their exact issued branch")
        main, product, physical = None, None, None
        inventory = False
        if os.path.lexists(root / ".git"):
            readback, metadata, old = _v10_previous_sources(root)
            main, _, _, product, physical = signedin_state(root, readback, metadata, old["raw"])
        else:
            # Historical static inventories carry no live branch authority.
            inventory = any(os.path.lexists(root / path) for path in SIGNEDIN_NEW)
            if inventory and not all(safe(root, path) and not (root / path).stat().st_mode & 0o111
                                     for path in SIGNEDIN_PATHS):
                raise ValueError("Incomplete signed-in source inventory")
        if selected and physical != branch:
            raise ValueError("Signed-in demo requires its actual clean Git checkout")
        authorities, faults = _before_signedin_stage(
            root, catalog, schema_errors, task_errors, identity, None if selected else branch,
            None if selected else paths,
        )
        registration = json.loads((root / V10_TASK).read_bytes())
        issuer = dict(registration, branch=SIGNEDIN_ISSUER, base_commit=SIGNEDIN_BASE,
                      execution_id="APBRA-160-20261126-V10-SIGNED-IN-DEMO-ISSUANCE",
                      allowed_paths=sorted(SIGNEDIN_PACKET))
        authorities += ((issuer, SIGNEDIN_PACKET),)
        if inventory:
            authorities += ((task, SIGNEDIN_PATHS),)
        elif physical == SIGNEDIN_PRODUCT or product:
            authorities += ((dict(task, base_commit=main), SIGNEDIN_PATHS),)
        return authorities, faults
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        return (), ["APBRA-160 signed-in demo issuance denied: " + str(error)]

# APBRA-160 issue the one-file Home pagination correction on the actual PR202 merge.
PAGER_BASE = "959f39a89911b05e278feedd0cdc8edd8e1d77d9"
PAGER_ISSUE_BASE = "a1ec568eefae3e4e8d41cafe6be239dc7c84fb20"
PAGER_TRANSPORT_PARENT = "bfb87010d2a4f7571069522ce57438a35f720391"
PAGER_TRANSPORT_HEAD = "5f4f082fb17358ed77d3c119d8f46ccd628ac179"
PAGER_BASE_TREE = "5429c192037029c4c58661a3d49f2b79a712e2db"
PAGER_PRIOR_RELEASE = "a1ec568eefae3e4e8d41cafe6be239dc7c84fb20"
PAGER_PRIOR_HEAD = "4d1314abc121bda921db2aee11d73897a38ee2a6"
PAGER_PRIOR_CHECKER = "a3de8de8c637c18f79972445016016096942e97e2a55ca3e0e14c807a7872564"
PAGER_ISSUER = "agent/APBRA-DEVOPS/APBRA-160-workspace-pagination-chevron-issuance"
PAGER_PRODUCT = "agent/APBRA-DEV-FE/APBRA-160-workspace-pagination-chevron"
PAGER_TASK = "tasks/APBRA-160-workspace-pagination-chevron-20261126.json"
PAGER_TEST = "tests/bootstrap/test_workspace_pagination_chevron_scope.py"
PAGER_PATHS = frozenset({INVITATION_READBACK_WRAPPER, PAGER_TASK, PAGER_TEST})
PAGER_CSS = "apps/web/src/style.css"
PAGER_STYLE = frozenset({PAGER_CSS})
PAGER_BEFORE = "aa9fbdcf08939765496366619cbe2d833fa0b86c"
PAGER_AFTER = "661c55c3dd7e7f4312863e95e693fd53f09c42a4"
INVITE_BEFORE = "df910c2cd12ba284d5ccb1fcc7df78c895dddd89"
INVITE_AFTER = "5d640d25164f952a1aeceb1924f488fec7a8218e"
PAGER_TASK_SHA = "1be87fed94d677de69755d00d7da43e635bd3b47168c03df8b2cc0c7cf1737b0"
PAGER_TEST_SHA = "7c54b5e355ddee0c8205ff321db45ab8d1fc3f35a5fafc630f180a652bf866e9"
PAGER_CHECKER_SHA = "03f65c866ebfab776c3c0d34da967a878098736788564ebec2020e19e407066c"
_before_pager_packet = v10_packet
_before_pager_v10 = v10_issuance_state
_before_pager_context = invitation_readback_context
_before_pager_browser = metadata_browser_witness
_before_pager_stage = stage_authorities
_before_pager_branch = issued_v7_branch


def pager_present(root):
    return any(os.path.lexists(root / path) for path in (PAGER_TASK, PAGER_TEST))


def issued_v7_branch(branch):
    return branch in (PAGER_ISSUER, PAGER_PRODUCT) or _before_pager_branch(branch)


def pager_packet(root, *, checker_bytes=None):
    """Verify the entire current packet, or its exact retained checker in a later qualified release."""
    pins = {**V10_PACKET_PINS, V10_ISSUANCE_TASK: V10_ISSUANCE_TASK_SHA,
            V10_ISSUANCE_TEST: V10_ISSUANCE_TEST_SHA, PAGER_TASK: PAGER_TASK_SHA, PAGER_TEST: PAGER_TEST_SHA}
    for path in V10_REGISTRATION | V10_ISSUANCE_PATHS | PAGER_PATHS:
        if not safe(root, path) or (root / path).stat().st_mode & 0o111:
            raise ValueError("Incomplete or unsafe pagination or predecessor packet: " + path)
    for path, digest in pins.items():
        if hashlib.sha256((root / path).read_bytes()).hexdigest() != digest:
            raise ValueError("Pagination or predecessor source differs: " + path)
    checker = (root / INVITATION_READBACK_WRAPPER).read_bytes() if checker_bytes is None else checker_bytes
    boundary = b"\n# APBRA-160 issue the one-file Home pagination correction on the actual PR202 merge.\n"
    declaration = ('PAGER_CHECKER_SHA = "' + PAGER_CHECKER_SHA + '"').encode()
    normal = declaration.replace(PAGER_CHECKER_SHA.encode(), b"0" * 64)
    if (checker.count(boundary) != 1 or checker.count(declaration) != 1
            or hashlib.sha256(checker.partition(boundary)[0]).hexdigest() != PAGER_PRIOR_CHECKER
            or hashlib.sha256(checker.replace(declaration, normal)).hexdigest() != PAGER_CHECKER_SHA):
        raise ValueError("Pagination checker or exact retained PR200 checker differs")


def v10_packet(root):
    if not pager_present(root):
        return _before_pager_packet(root)
    pager_packet(root)
    marker = b"\n# APBRA-160 issue the one-file Home pagination " + b"correction on the actual PR202 merge.\n"
    prefix = (root / INVITATION_READBACK_WRAPPER).read_bytes().split(marker)[0]
    return signedin_packet(root, checker_bytes=prefix)


def pager_style(root, metadata, revision):
    entry = metadata["git"](root, "ls-tree", revision, "--", PAGER_CSS)
    match = re.fullmatch(rb"100644 blob ([0-9a-f]{40})\tapps/web/src/style\.css\n", entry)
    if match is None:
        raise ValueError("Pagination stylesheet is absent or its mode differs")
    return match.group(1).decode()


def pager_invitation_head(root, metadata, readback, base, child, paths, approved_style):
    frozen = readback["FROZEN"]
    git, changed, entries = metadata["git"], metadata["changed"], readback["entries"]
    if (readback["parents"](root, git, child) != [frozen, base]
            or changed(root, base, child) != paths or pager_style(root, metadata, child) != approved_style
            or entries(root, metadata, child, paths - PAGER_STYLE)
            != entries(root, metadata, frozen, paths - PAGER_STYLE)):
        raise ValueError("Invitation refresh differs from its exact frozen source and permitted stylesheet")


def pager_state(root, readback, metadata, raw):
    """Prove both finite release orders before any historical read is projected."""
    git, ref, changed = metadata["git"], metadata["ref"], metadata["changed"]
    readback["require_checkout"](root, metadata)
    main, head = ref(root, metadata["MAIN"]), ref(root, "HEAD")
    if (ref(root, PAGER_BASE + "^{tree}") != PAGER_BASE_TREE
            or readback["parents"](root, git, PAGER_BASE) != [PAGER_TRANSPORT_PARENT, PAGER_TRANSPORT_HEAD]
            or not metadata["owner_merge"](root, PAGER_BASE, V10_PRODUCT_BRANCH, V10_RESERVED)
            or not metadata["ancestor"](root, PAGER_BASE, main) or not metadata["ancestor"](root, main, head)):
        raise ValueError("Pagination requires the exact ordinary PR201 transport release")
    if (readback["parents"](root, git, PAGER_PRIOR_RELEASE) != [PAGER_BASE, PAGER_PRIOR_HEAD]
            or not metadata["owner_merge"](root, PAGER_PRIOR_RELEASE, SIGNEDIN_ISSUER, SIGNEDIN_PACKET)
            or not metadata["ancestor"](root, PAGER_PRIOR_RELEASE, main)):
        raise ValueError("Pagination reissue requires the actual earlier signed-in ordinary release")
    previous = SIGNEDIN_PACKET - {INVITATION_READBACK_WRAPPER}
    if (readback["entries"](root, metadata, PAGER_PRIOR_RELEASE, previous)
            != readback["entries"](root, metadata, head, previous)
            or not metadata["matches_commit"](root, previous, PAGER_PRIOR_RELEASE, raw)):
        raise ValueError("Earlier signed-in task or test committed or working entry differs")
    frozen = readback["FROZEN"]
    paths = changed(root, readback["FROZEN_PARENT"], frozen)
    if (len(paths) != 28 or PAGER_CSS not in paths or ref(root, frozen + "^{tree}") != readback["FROZEN_TREE"]
            or pager_style(root, metadata, PAGER_BASE) != PAGER_BEFORE):
        raise ValueError("Retained pagination or invitation input differs")
    issuer = product = invitation = None
    expected_style = PAGER_BEFORE
    for revision in git(root, "rev-list", "--first-parent", "--reverse", PAGER_PRIOR_RELEASE + ".." + main).decode().split():
        parents = readback["parents"](root, git, revision)
        base = parents[0]
        delta = changed(root, base, revision)
        if delta & PAGER_PATHS:
            if (issuer or base != PAGER_ISSUE_BASE
                    or not metadata["owner_merge"](root, revision, PAGER_ISSUER, PAGER_PATHS)
                    or not metadata["matches_commit"](root, PAGER_PATHS, revision, raw)):
                raise ValueError("Pagination issuance or continued governance bytes differ")
            issuer = revision
        if delta == SIGNEDIN_PATHS:
            if not metadata["owner_merge"](root, revision, SIGNEDIN_PRODUCT, SIGNEDIN_PATHS):
                raise ValueError("Signed-in sibling product needs its ordinary release")
        elif delta & paths:
            if delta == PAGER_STYLE and issuer and not product:
                if not metadata["owner_merge"](root, revision, PAGER_PRODUCT, PAGER_STYLE):
                    raise ValueError("Pagination stylesheet requires its ordinary issued release")
                expected_style = INVITE_AFTER if invitation else PAGER_AFTER
                product = revision
            elif delta == paths and not invitation and len(parents) == 2:
                expected_style = INVITE_AFTER if product else INVITE_BEFORE
                pager_invitation_head(root, metadata, readback, base, parents[1], paths, expected_style)
                expected = "Merge pull request #185 from haseebulhaque/" + readback["INVITATION_BRANCH"]
                if (git(root, "show", "-s", "--format=%cn <%ce>%n%s", revision).decode().splitlines()
                        != ["GitHub <noreply@github.com>", expected]
                        or ref(root, revision + "^{tree}") != ref(root, parents[1] + "^{tree}")):
                    raise ValueError("Original invitation ordinary merge identity or tree differs")
                invitation = revision
            else:
                raise ValueError("Unissued change to the pagination or invitation entries")
            if pager_style(root, metadata, revision) != expected_style:
                raise ValueError("Effective pagination stylesheet blob differs")

    branch = None
    delta = changed(root, main, head)
    if issuer is None:
        if main != PAGER_ISSUE_BASE or not docs_checkout_candidate(
                root, readback, metadata, raw, main, PAGER_ISSUER, PAGER_PATHS):
            raise ValueError("Pagination issuance requires its exact clean three-file candidate")
        branch = PAGER_ISSUER
    elif (not metadata["matches_commit"](root, PAGER_PATHS, head, raw)
          or readback["entries"](root, metadata, issuer, PAGER_PATHS)
          != readback["entries"](root, metadata, head, PAGER_PATHS)):
        raise ValueError("Effective pagination issuance differs")
    if delta == SIGNEDIN_PATHS:
        if not docs_checkout_candidate(root, readback, metadata, raw, main, SIGNEDIN_PRODUCT, SIGNEDIN_PATHS):
            raise ValueError("Signed-in sibling candidate requires its exact physical checkout")
    elif delta & paths:
        if delta == PAGER_STYLE and issuer and not product:
            if not docs_checkout_candidate(root, readback, metadata, raw, main, PAGER_PRODUCT, PAGER_STYLE):
                raise ValueError("Pagination requires its exact clean FE candidate")
            expected_style = INVITE_AFTER if invitation else PAGER_AFTER
            branch = PAGER_PRODUCT
        elif delta == paths and not invitation:
            # PR185 is refreshed by merging main into the frozen source. Its second
            # parent is deliberately different from a single-commit FE proposal.
            if not readback["actual_branch"](root, metadata, readback["INVITATION_BRANCH"]):
                raise ValueError("Invitation candidate requires its original branch")
            attached = git(root, "branch", "--show-current").decode().strip()
            child = head
            if attached:
                if attached != readback["INVITATION_BRANCH"] or os.environ.get("PR_HEAD_SHA") not in (None, "", head):
                    raise ValueError("Invitation branch or reported head differs")
            else:
                child = os.environ.get("PR_HEAD_SHA", "")
                if (readback["parents"](root, git, head) != [main, child]
                        or ref(root, head + "^{tree}") != ref(root, child + "^{tree}")):
                    raise ValueError("Invitation hosted checkout differs")
            expected_style = INVITE_AFTER if product else INVITE_BEFORE
            pager_invitation_head(root, metadata, readback, main, child, paths, expected_style)
            if (git(root, "status", "--porcelain", "--untracked-files=all", "-z")
                    or not metadata["matches_commit"](root, paths, head, raw)):
                raise ValueError("Invitation checkout differs from its reviewed entries")
        else:
            raise ValueError("Candidate changes protected invitation or pagination entries outside scope")
    if (pager_style(root, metadata, head) != expected_style or not safe(root, PAGER_CSS)
            or (root / PAGER_CSS).stat().st_mode & 0o111 or not metadata["matches_commit"](root, PAGER_STYLE, head, raw)):
        raise ValueError("Working or committed pagination stylesheet differs")
    return main, head, issuer, product, invitation, branch


def v10_issuance_state(root, readback, metadata, raw):
    if not pager_present(root):
        return _before_pager_v10(root, readback, metadata, raw)
    v10_packet(root)
    main, head, issuer, _, _, _ = pager_state(root, readback, metadata, raw)
    def first_touch(origin, sources, lower, upper, paths):
        found = readback["first_touch"](origin, sources, lower, upper, paths)
        if issuer and found == issuer and paths & PAGER_PATHS == {INVITATION_READBACK_WRAPPER}:
            return readback["first_touch"](origin, sources, issuer, upper, paths)
        return found

    return _before_pager_v10(root, dict(readback, first_touch=first_touch), metadata, raw)


def invitation_readback_context(root):
    readback, state, metadata, old = _before_pager_context(root)
    if not pager_present(root):
        return readback, state, metadata, old

    def invitation_prior(origin, sources, current, invitation, raw):
        # First authenticate every actual changed entry, transition and both merge
        # levels. Only the already proved CSS release may precede the invitation.
        base_reader, base_metadata, actual = _v10_previous_sources(origin)
        main, head, _, product, release, physical = pager_state(origin, base_reader, base_metadata, actual["raw"])
        original = readback["invitation_release_before"]
        if not product and physical != PAGER_PRODUCT:
            return original(origin, sources, current, invitation, raw)

        def history_changed(checkout, parent, revision):
            delta = sources["changed"](checkout, parent, revision)
            if revision == product and delta == PAGER_STYLE:
                return set()
            return delta

        def historical_git(checkout, *args):
            result = sources["git"](checkout, *args)
            # The immutable invitation reader compares raw ls-tree rows for its
            # 28 paths. Only the verified combined CSS row has a historical form.
            if (len(args) > 3 and args[:2] == ("ls-tree", "-rz")
                    and args[3:] == ("--", *sorted(invitation["P"]))
                    and sources["ref"](checkout, args[2]) in {main, head, release}):
                new = ("100644 blob " + INVITE_AFTER + "\t" + PAGER_CSS + "\0").encode()
                old_row = new.replace(INVITE_AFTER.encode(), INVITE_BEFORE.encode(), 1)
                if new in result:
                    return result.replace(new, old_row, 1)
            return result

        historical = dict(sources, git=historical_git, changed=history_changed)
        return original(origin, historical, current, invitation, raw)

    def browser_snapshot(historical, invitation_paths, prior, protected):
        # The invitation's prior can itself have a separately released cosmetic
        # stylesheet. Establish the real release and check its preimage before
        # the original browser snapshot compares that one historical digest.
        base_reader, base_metadata, actual = _v10_previous_sources(root)
        main, _, _, product, _, physical = pager_state(root, base_reader, base_metadata, actual["raw"])
        before_css = base_reader["parents"](root, base_metadata["git"], product)[0] if product else main
        if ((product or physical == PAGER_PRODUCT) and pager_style(root, base_metadata, before_css) == PAGER_BEFORE):
            original = historical["files_match"]

            def match(origin, expected, ref=None):
                if PAGER_CSS not in expected or ref not in (None, base_metadata["MAIN"], prior):
                    return original(origin, expected, ref)
                other = {path: digest for path, digest in expected.items() if path != PAGER_CSS}
                return (original(origin, other, ref)
                        and original(origin, {PAGER_CSS: expected[PAGER_CSS]}, before_css))

            historical = dict(historical, files_match=match)
        return readback["historical_with_invitation"](historical, invitation_paths, prior, protected)

    return dict(readback, invitation_release_before=invitation_prior,
                historical_with_invitation=browser_snapshot), state, metadata, old


def metadata_browser_witness(root, checker, context, overlap, candidate, module, old):
    witness = _before_pager_browser(root, checker, context, overlap, candidate, module, old)
    if witness or not pager_present(root):
        return witness
    # Before PR185 is released the original code uses its unchanged-source reader.
    # Retry that same protected snapshot with only physically proved preimages.
    if (context != checker["delivery_context"](root) or context[1] == METADATA_ISSUANCE_BRANCH
            or not module["released_issuance"](root, old["raw"])):
        return set()
    reader, metadata, actual = _v10_previous_sources(root)
    main, _, _, product, invitation, physical = pager_state(root, reader, metadata, actual["raw"])
    if invitation or not (product or physical == PAGER_PRODUCT):
        return set()
    snapshot_paths = PAGER_STYLE
    invite = None
    if context[0] == "APBRA-184":
        modules, faults = finite_modules(root)
        invite = next((stage for stage in modules if stage["KEY"] == "184"), None)
        if faults or not invite or context[1:] != (invite["B"], invite["P"]):
            return set()
        snapshot_paths = invite["P"]
    view, _, _, _ = invitation_readback_context(root)
    witness = released_invitation_browser_witness(root, checker, context, overlap, candidate, view,
                                                 {"P": snapshot_paths}, main)
    if invite and witness == set(overlap):
        return invite["qualified_paths"](root, checker, *context, overlap, candidate)
    return witness


def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    selected = branch in (PAGER_ISSUER, PAGER_PRODUCT)
    if not pager_present(root):
        if selected or paths and paths & {PAGER_TEST, PAGER_TASK}:
            return (), ["Pagination execution has not been issued"]
        return _before_pager_stage(root, catalog, schema_errors, task_errors, identity, branch, paths)
    try:
        v10_packet(root)
        task = json.loads((root / PAGER_TASK).read_bytes())
        source = json.loads((root / V10_SOURCE).read_bytes())
        historical = json.loads((root / "docs/source-register.json").read_bytes())
        schema = json.loads((root / "contracts/engineering/task-contract.schema.json").read_bytes())
        if (task["base_commit"] != PAGER_ISSUE_BASE or schema_errors(schema, task)
                or task_errors(task, catalog, {"sources": historical["sources"] + source["sources"]})):
            raise ValueError("Pagination task or accepted sources differ")
        physical = None
        main = PAGER_BASE
        if os.path.lexists(root / ".git"):
            readback, metadata, old = _v10_previous_sources(root)
            main, _, _, _, _, physical = pager_state(root, readback, metadata, old["raw"])
        expected = PAGER_PATHS if branch == PAGER_ISSUER else PAGER_STYLE
        if selected and (identity != "APBRA-160" or paths != expected or physical != branch):
            raise ValueError("Pagination requires its exact issued identity, scope and Git checkout")
        if not selected and paths and paths & {PAGER_TASK, PAGER_TEST}:
            raise ValueError("Pagination issuance files require their selected governance branch")
        authorities, faults = _before_pager_stage(root, catalog, schema_errors, task_errors, identity,
                                                 None if selected else branch, None if selected else paths)
        issuer = dict(json.loads((root / V10_TASK).read_bytes()), branch=PAGER_ISSUER,
                      execution_id="APBRA-160-20261127-HOME-PAGINATION-PR202", base_commit=PAGER_ISSUE_BASE,
                      allowed_paths=sorted(PAGER_PATHS))
        return authorities + ((issuer, PAGER_PATHS), (dict(task, base_commit=main), PAGER_STYLE)), faults
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        return (), ["APBRA-160 pagination registration denied: " + str(error)]

# The prior signed-in registration is an exact protected release whose checker
# remains the authenticated prefix of this concrete pagination reissue.
_prior_signedin_state_for_pager = signedin_state


def signedin_state(root, readback, metadata, raw):
    main, head, issuer, product, _, physical = pager_state(root, readback, metadata, raw)
    shared = {INVITATION_READBACK_WRAPPER}

    def changed(origin, lower, upper):
        delta = metadata["changed"](origin, lower, upper)
        if issuer and upper == issuer and delta == PAGER_PATHS:
            return delta - shared
        if delta == PAGER_STYLE and (product and upper == product or upper == head and physical == PAGER_PRODUCT):
            return set()
        return delta

    def matches(origin, paths, rev, incoming):
        if paths == SIGNEDIN_PACKET and rev == PAGER_PRIOR_RELEASE:
            def old_checker(checkout, path):
                return (metadata["git"](checkout, "show", PAGER_PRIOR_RELEASE + ":" + path)
                        if path == INVITATION_READBACK_WRAPPER else incoming(checkout, path))
            return metadata["matches_commit"](origin, paths, rev, old_checker)
        return metadata["matches_commit"](origin, paths, rev, incoming)

    def previous_entry(origin, sources, revision, paths):
        value = readback["entries"](origin, sources, revision, paths)
        source = sources["ref"](origin, revision)
        if paths == SIGNEDIN_PACKET and source == head:
            now = readback["entries"](origin, sources, revision, shared)
            then = readback["entries"](origin, sources, PAGER_PRIOR_RELEASE, shared)
        elif (PAGER_CSS in paths and source != readback["FROZEN"]
                and paths == metadata["changed"](origin, readback["FROZEN_PARENT"], readback["FROZEN"])
                and pager_style(origin, sources, source) == INVITE_AFTER):
            now = readback["entries"](origin, sources, revision, PAGER_STYLE)
            then = readback["entries"](origin, sources, readback["FROZEN"], PAGER_STYLE)
        else:
            return value
        if not now or not then or value.count(now) != 1:
            raise ValueError("Signed-in predecessor retained entry differs")
        return value.replace(now, then, 1)

    return _prior_signedin_state_for_pager(
        root, dict(readback, entries=previous_entry), dict(metadata, changed=changed, matches_commit=matches), raw,
    )

# APBRA-160 preserve historical fixture assertions through the signed-in demo.
from contextvars import ContextVar
from functools import wraps

HISTORICAL_FIXTURE_MARKER = (
    b"\n# APBRA-160 preserve historical fixture assertions " b"through the signed-in demo.\n"
)
HISTORICAL_FIXTURE_BASE = "083c47e9d274f5c955dbf37d4368c1682044bacc"
HISTORICAL_FIXTURE_HOME_HEAD = "cc7bdc600c98997291a6866c16b68dfd5e07f9b8"
HISTORICAL_FIXTURE_HOME_TREE = "cd21a34b0ce663117686aa1a64ee9a2a66988b5e"
HISTORICAL_FIXTURE_BRANCH = "agent/APBRA-DEVOPS/APBRA-160-foundry-v10-historical-fixtures"
HISTORICAL_FIXTURE_RECEIVER_TEST = "apps/api/tests/test_foundry_memory_handoff.py"
HISTORICAL_FIXTURE_TEST_DIGESTS = {
    HISTORICAL_FIXTURE_RECEIVER_TEST: "e1ee35345936152e1d09cc1227b5e8550c19d0469f3b2cfc48f4a8aacf82af43",
    "tests/bootstrap/test_recovered_native_registration_scope.py": "64d79dfd6207262f530a88ff76f1d626b66b4b5bdba39bd64758f7bad89210fd",
    "tests/bootstrap/test_ci_browser_registration_v3_scope.py": "049e83c3e801a1b52e83c538b09758e306cb744bb2174871f417b850a20b2f35",
}
HISTORICAL_FIXTURE_PATHS = frozenset(HISTORICAL_FIXTURE_TEST_DIGESTS) | {INVITATION_READBACK_WRAPPER}
HISTORICAL_FIXTURE_ORIGINALS = {
    INVITATION_READBACK_WRAPPER: "40d05c012efb74d5382848b78bcd5d3d71948d6468c5864108c8b702d15f65cb",
    HISTORICAL_FIXTURE_RECEIVER_TEST: "c5866aa20e4fa8557aee56967bb319385d38b675bec232414660d04aedaecd77",
    "tests/bootstrap/test_recovered_native_registration_scope.py": "101db1fc1b584acd8e601f9bf062cfe5dda46e45c92b03be7767fddc3c198bf9",
    "tests/bootstrap/test_ci_browser_registration_v3_scope.py": "3e217e4c3a14310c876f5969b8f1b0bd9684371373b20f4e9a6daec6078762ef",
}
HISTORICAL_FIXTURE_CHECKER_SHA = "f1ed7781cfa32ed828f77ff038989659ef54e3359fac9c7eb1e16bb845791a99"
_before_historical_fixture_branch = issued_v7_branch
_before_historical_fixture_packet = v10_packet
_before_historical_fixture_pager = pager_state
_before_historical_fixture_signedin = signedin_state
_before_historical_fixture_v10_issuance = v10_issuance_state
_before_historical_fixture_stage = stage_authorities
_before_historical_fixture_browser = metadata_browser_witness
_before_historical_fixture_released_browser = released_invitation_browser_witness
_before_historical_fixture_qualified = qualified_paths
_historical_fixture_invocation = ContextVar("historical_fixture_invocation", default=None)


def historical_fixture_invocation(check):
    @wraps(check)
    def run(root, *args, **kwargs):
        active = _historical_fixture_invocation.get()
        if active is not None and active[0] == root:
            return check(root, *args, **kwargs)
        token = _historical_fixture_invocation.set((root, {}))
        try:
            return check(root, *args, **kwargs)
        finally:
            _historical_fixture_invocation.reset(token)

    return run


def historical_fixture_proof(root, key, verify):
    # A single checker traversal calls the same physical readers through
    # several earlier modules. Reuse their proved results only in that
    # traversal. Separate checker calls always reread refs and working bytes.
    active = _historical_fixture_invocation.get()
    if active is None or active[0] != root:
        return verify()
    proofs = active[1]
    if key not in proofs:
        proofs[key] = verify()
    return proofs[key]


def issued_v7_branch(branch):
    return branch == HISTORICAL_FIXTURE_BRANCH or _before_historical_fixture_branch(branch)


def historical_fixture_present(root):
    if (not safe(root, INVITATION_READBACK_WRAPPER)
            or HISTORICAL_FIXTURE_MARKER not in (root / INVITATION_READBACK_WRAPPER).read_bytes()):
        return False
    if pager_present(root):
        return True
    if not os.path.lexists(root / ".git"):
        return False

    def checkout_reaches_base():
        # Earlier fixtures intentionally use the current wrapper without the
        # later packet. A real PR203 descendant cannot opt out by deleting it.
        return any(subprocess.run(
            ["git", "--no-replace-objects", "-C", str(root), "merge-base", "--is-ancestor",
             HISTORICAL_FIXTURE_BASE, target],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10,
        ).returncode == 0 for target in ("refs/remotes/origin/main", "HEAD"))

    return historical_fixture_proof(root, "checkout_reaches_base", checkout_reaches_base)


def historical_fixture_packet(root):
    for path in HISTORICAL_FIXTURE_PATHS:
        if not safe(root, path) or (root / path).stat().st_mode & 0o111:
            raise ValueError("Unsafe or incomplete historical fixture correction: " + path)
    checker = (root / INVITATION_READBACK_WRAPPER).read_bytes()
    declaration = ('HISTORICAL_FIXTURE_CHECKER_SHA = "' + HISTORICAL_FIXTURE_CHECKER_SHA + '"').encode()
    normalized = b'HISTORICAL_FIXTURE_CHECKER_SHA = "' + b"0" * 64 + b'"'
    prefix = checker.partition(HISTORICAL_FIXTURE_MARKER)[0]
    if (checker.count(HISTORICAL_FIXTURE_MARKER) != 1 or checker.count(declaration) != 1
            or hashlib.sha256(prefix).hexdigest() != HISTORICAL_FIXTURE_ORIGINALS[INVITATION_READBACK_WRAPPER]
            or hashlib.sha256(checker.replace(declaration, normalized, 1)).hexdigest()
            != HISTORICAL_FIXTURE_CHECKER_SHA):
        raise ValueError("Historical fixture correction or retained PR203 checker bytes differ")
    for path, expected in HISTORICAL_FIXTURE_TEST_DIGESTS.items():
        if hashlib.sha256((root / path).read_bytes()).hexdigest() != expected:
            raise ValueError("Historical fixture correction test bytes differ: " + path)
    return prefix


def v10_packet(root):
    if not historical_fixture_present(root):
        return _before_historical_fixture_packet(root)
    prefix = historical_fixture_packet(root)
    pager_packet(root, checker_bytes=prefix)
    marker = b"\n# APBRA-160 issue the one-file Home pagination " b"correction on the actual PR202 merge.\n"
    return signedin_packet(root, checker_bytes=prefix.partition(marker)[0])


def historical_fixture_checkout_changed(root, readback, metadata, main, head):
    if head == main:
        return False
    paths = HISTORICAL_FIXTURE_PATHS
    changed, git, ref = metadata["changed"], metadata["git"], metadata["ref"]
    if changed(root, main, head) & paths:
        return True
    frozen, branch = readback["FROZEN"], readback["INVITATION_BRANCH"]
    if (readback["parents"](root, git, head) == [frozen, main]
            and git(root, "branch", "--show-current").decode().strip() == branch
            and readback["actual_branch"](root, metadata, branch)
            and os.environ.get("PR_HEAD_SHA") in (None, "", head)
            and os.environ.get("GITHUB_BASE_REF") in (None, "", "main")):
        # PR185's exact direct refresh adds a single merge to main through its
        # second parent. Its frozen first-parent history predates this proof.
        invitation = changed(root, readback["FROZEN_PARENT"], frozen)
        style = pager_style(root, metadata, head)
        if (len(invitation) == 28 and PAGER_CSS in invitation
                and ref(root, frozen + "^{tree}") == readback["FROZEN_TREE"]
                and style in (INVITE_BEFORE, INVITE_AFTER)
                and not git(root, "status", "--porcelain", "--untracked-files=all", "-z")):
            pager_invitation_head(root, metadata, readback, main, head, invitation, style)
            return False
    return bool(readback["first_touch"](root, metadata, main, head, paths))


def historical_fixture_correction_state(root, readback, metadata, raw):
    """Authenticate the exact Home merge and correction before using either historical view."""
    readback["require_checkout"](root, metadata)
    git, ref, ancestor = metadata["git"], metadata["ref"], metadata["ancestor"]
    base, paths = HISTORICAL_FIXTURE_BASE, HISTORICAL_FIXTURE_PATHS
    main, head = ref(root, metadata["MAIN"]), ref(root, "HEAD")
    parents = readback["parents"]
    if (ref(root, base + "^{tree}") != HISTORICAL_FIXTURE_HOME_TREE
            or parents(root, git, base) != [PAGER_PRIOR_RELEASE, HISTORICAL_FIXTURE_HOME_HEAD]
            or git(root, "show", "-s", "--format=%s", base).decode().strip()
            != "Merge pull request #203 from haseebulhaque/" + PAGER_ISSUER
            or not metadata["owner_merge"](root, base, PAGER_ISSUER, PAGER_PATHS)
            or not ancestor(root, base, main) or not ancestor(root, main, head)):
        raise ValueError("Historical fixture correction requires the original PR203 merge on protected main")
    historical_fixture_packet(root)
    for path, expected in HISTORICAL_FIXTURE_ORIGINALS.items():
        mode = git(root, "ls-tree", base, "--", path).split(b" ", 1)[0]
        if mode != b"100644" or hashlib.sha256(git(root, "show", base + ":" + path)).hexdigest() != expected:
            raise ValueError("Original historical fixture entry differs: " + path)
    if main == base:
        if not docs_checkout_candidate(root, readback, metadata, raw, base, HISTORICAL_FIXTURE_BRANCH, paths):
            raise ValueError("Historical fixture correction requires its clean direct or hosted four-file candidate")
        return main, head, None

    first_touch = readback["first_touch"]
    release = first_touch(root, metadata, base, main, paths)
    if (release is None or parents(root, git, release)[0] != base
            or not metadata["owner_merge"](root, release, HISTORICAL_FIXTURE_BRANCH, paths)
            or (release != main and first_touch(root, metadata, release, main, paths))
            or historical_fixture_checkout_changed(root, readback, metadata, main, head)
            or not all(metadata["matches_commit"](root, paths, revision, raw)
                       for revision in dict.fromkeys((release, main, head)))):
        raise ValueError("Historical fixture correction requires its ordinary merge and continued exact entries")
    return main, head, release


def historical_fixture_state(root):
    """Use the unprojected Git reader to authenticate the correction transition."""
    def verify():
        readback, metadata, original = _v10_previous_sources(root)
        return historical_fixture_correction_state(root, readback, metadata, original["raw"])

    return historical_fixture_proof(root, "correction", verify)


def historical_fixture_previous_changes(metadata, release):
    changed = metadata["changed"]

    def before(root, lower, upper):
        delta = changed(root, lower, upper)
        if release and upper == release and lower == HISTORICAL_FIXTURE_BASE:
            return delta - {INVITATION_READBACK_WRAPPER}
        return delta

    return dict(metadata, changed=before)


def pager_state(root, readback, metadata, raw):
    if not historical_fixture_present(root):
        return _before_historical_fixture_pager(root, readback, metadata, raw)
    return historical_fixture_proof(root, "pager", lambda: historical_fixture_pager_state(root))


def historical_fixture_pager_state(root):
    # These are physical states. Use the real reader here so that a projected
    # caller cannot supply weaker ancestry, comparison or filesystem checks.
    readback, metadata, original = _v10_previous_sources(root)
    raw = original["raw"]
    _, head, release = historical_fixture_state(root)
    wrapper = {INVITATION_READBACK_WRAPPER}
    previous_checker = historical_fixture_packet(root)
    matches = metadata["matches_commit"]

    def previous_matches(origin, paths, revision, read):
        if paths == PAGER_PATHS and metadata["ref"](origin, revision) == HISTORICAL_FIXTURE_BASE:
            return (matches(origin, wrapper, revision, lambda _root, _path: previous_checker)
                    and matches(origin, paths - wrapper, revision, read))
        return matches(origin, paths, revision, read)

    def previous_entries(origin, sources, revision, paths):
        entries = readback["entries"]
        if paths == PAGER_PATHS and sources["ref"](origin, revision) == head:
            return entries(origin, sources, HISTORICAL_FIXTURE_BASE, wrapper) + entries(
                origin, sources, revision, paths - wrapper,
            )
        return entries(origin, sources, revision, paths)

    projected = historical_fixture_previous_changes(metadata, release)
    return _before_historical_fixture_pager(
        root, dict(readback, entries=previous_entries), dict(projected, matches_commit=previous_matches), raw,
    )


def signedin_state(root, readback, metadata, raw):
    if not historical_fixture_present(root):
        return _before_historical_fixture_signedin(root, readback, metadata, raw)

    def verify():
        reader, source, original = _v10_previous_sources(root)
        _, _, release = historical_fixture_state(root)
        return _before_historical_fixture_signedin(
            root, reader, historical_fixture_previous_changes(source, release), original["raw"],
        )

    return historical_fixture_proof(root, "signedin", verify)


def v10_issuance_state(root, readback, metadata, raw):
    if historical_fixture_present(root):
        _, _, release = historical_fixture_state(root)
        metadata = historical_fixture_previous_changes(metadata, release)
    return _before_historical_fixture_v10_issuance(root, readback, metadata, raw)


@historical_fixture_invocation
def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    selected = branch == HISTORICAL_FIXTURE_BRANCH
    if not historical_fixture_present(root):
        if selected:
            return (), ["APBRA-160 historical fixture correction packet is absent"]
        return _before_historical_fixture_stage(root, catalog, schema_errors, task_errors, identity, branch, paths)
    try:
        v10_packet(root)
        bootstrap_tests = HISTORICAL_FIXTURE_PATHS - {
            INVITATION_READBACK_WRAPPER, HISTORICAL_FIXTURE_RECEIVER_TEST,
        }
        if paths and paths & bootstrap_tests and not selected:
            raise ValueError("Historical fixture correction tests require their exact selected branch")
        physical = os.path.lexists(root / ".git")
        # The earlier memory/runtime checkers still evaluate their original
        # literal task scopes. Any real receiver-test change is ruled out by
        # the same exact correction checkout proof as the bootstrap files.
        release = historical_fixture_state(root)[2] if physical else None
        if selected:
            if not physical or identity != "APBRA-160" or paths != HISTORICAL_FIXTURE_PATHS:
                raise ValueError("Historical fixture correction requires its issued identity, exact scope and Git checkout")
            if release:
                raise ValueError("Historical fixture correction was already released")
        authorities, faults = _before_historical_fixture_stage(
            root, catalog, schema_errors, task_errors, identity, None if selected else branch,
            None if selected else paths,
        )
        if not selected:
            return authorities, faults
        task = dict(
            json.loads((root / V10_TASK).read_bytes()),
            branch=HISTORICAL_FIXTURE_BRANCH, base_commit=HISTORICAL_FIXTURE_BASE,
            execution_id="APBRA-160-20261127-HISTORICAL-FIXTURE-CORRECTION",
            objective="Run historical assertions on immutable sources and keep current product validation separate.",
            allowed_paths=sorted(HISTORICAL_FIXTURE_PATHS),
            restricted_paths=[".github/**", "docs/**", "tasks/**", "infra/**", "packages/**", "workers/**",
                              ".env*", "**/.env", "local-data/**"],
            actual_authenticated_actor="Codex through GitHub haseebulhaque (30074430), APBRA-DEVOPS 0.1.",
        )
        return authorities + ((task, HISTORICAL_FIXTURE_PATHS),), faults
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        return (), ["APBRA-160 historical fixture correction denied: " + str(error)]


def released_invitation_browser_witness(root, checker, context, overlap, candidate, readback,
                                        invitation, prior):
    if historical_fixture_present(root):
        historical_fixture_state(root)
        previous_projection = readback["historical_with_invitation"]

        def project(original, paths, previous, protected):
            preserved = previous_projection(original, paths, previous, protected)

            def files_match(origin, expected, ref=None):
                if ref not in (None, "refs/remotes/origin/main") or HISTORICAL_FIXTURE_RECEIVER_TEST not in expected:
                    return preserved["files_match"](origin, expected, ref)
                retained = {HISTORICAL_FIXTURE_RECEIVER_TEST: expected[HISTORICAL_FIXTURE_RECEIVER_TEST]}
                others = {path: digest for path, digest in expected.items() if path not in retained}
                return (preserved["files_match"](origin, others, ref)
                        and original["files_match"](origin, retained, HISTORICAL_FIXTURE_BASE))

            return dict(preserved, files_match=files_match)

        readback = dict(readback, historical_with_invitation=project)
    return _before_historical_fixture_released_browser(
        root, checker, context, overlap, candidate, readback, invitation, prior,
    )


def metadata_browser_witness(root, checker, context, overlap, candidate, module, old):
    witness = _before_historical_fixture_browser(root, checker, context, overlap, candidate, module, old)
    if witness or not historical_fixture_present(root):
        return witness
    if (context != checker["delivery_context"](root) or context[1] == METADATA_ISSUANCE_BRANCH
            or not module["released_issuance"](root, old["raw"])):
        return set()
    readback, metadata, actual = _v10_previous_sources(root)
    main, _, _, _, invitation, _ = pager_state(root, readback, metadata, actual["raw"])
    if invitation:
        return set()
    active_invitation = None
    if context[0] == "APBRA-184":
        modules, faults = finite_modules(root)
        active_invitation = next((item for item in modules if item["KEY"] == "184"), None)
        if faults or not active_invitation or context[1:] != (active_invitation["B"], active_invitation["P"]):
            return set()
    historical, _, _, _ = invitation_readback_context(root)
    witness = released_invitation_browser_witness(
        root, checker, context, overlap, candidate, historical, active_invitation or {"P": set()}, main,
    )
    if active_invitation and witness == set(overlap):
        return active_invitation["qualified_paths"](root, checker, *context, overlap, candidate)
    return witness


@historical_fixture_invocation
def qualified_paths(root, checker, identity, branch, paths, overlap, candidate):
    return _before_historical_fixture_qualified(root, checker, identity, branch, paths, overlap, candidate)

# APBRA-160 issue the isolated report copy on the actual PR205 release.
ISOLATED_COPY_MARKER = b"\n# APBRA-160 issue the isolated report copy on the actual PR205 release.\n"
ISOLATED_COPY_BASE = "cf867152b3b9fef3ccf865c5570cf67f7a5bca95"
ISOLATED_COPY_BASE_TREE = "a5768c8e712fbef4e79a4e5ccc2c1a3532bb3f7f"
ISOLATED_COPY_PRIOR_CHECKER = "67fff35f4a9149563239fdfeefd3f0f19f3c167d793cfc07704076ca8807389f"
ISOLATED_COPY_CHECKER_SHA = "ec48a76acdcfff75e204d8ef781758d9378caa2f24b690b9576b6995fe302222"
ISOLATED_COPY_PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-foundry-isolated-copy"
ISOLATED_COPY_ISSUER = ISOLATED_COPY_PRODUCT + "-issuance"
ISOLATED_COPY_TASK = "tasks/APBRA-160-foundry-isolated-copy-20261130.json"
ISOLATED_COPY_TEST = "tests/bootstrap/test_foundry_isolated_copy_scope.py"
ISOLATED_COPY_ADDITIONS = frozenset({ISOLATED_COPY_TASK, ISOLATED_COPY_TEST})
ISOLATED_COPY_PACKET = ISOLATED_COPY_ADDITIONS | {INVITATION_READBACK_WRAPPER}
ISOLATED_COPY_PRODUCT_PATHS = V10_RESERVED | {
    "apps/api/src/apbra_api/foundry_memory_handoff.py",
    "apps/api/src/apbra_api/foundry_v10_demo_receiver.py",
    "apps/api/src/apbra_api/native_response_api.py",
    "apps/api/tests/test_foundry_v10_demo_receiver.py",
    "apps/api/tests/test_native_response_integration.py",
}
ISOLATED_COPY_EXECUTION = "APBRA-160-20261130-FOUNDRY-ISOLATED-COPY"
ISOLATED_COPY_PINS = {
    ISOLATED_COPY_TASK: "4193a52825d9e0c2fcf8106374747c4d2a8a21272f069e980aab1befc9da2c27",
    ISOLATED_COPY_TEST: "c5646b6a05e82e75c618c41d94c061f8777de16e682eb26eb33293b9af5345bb",
}
_before_isolated_copy_branch = issued_v7_branch
_before_isolated_copy_sources = _v10_previous_sources
_before_isolated_copy_fixture_packet = historical_fixture_packet
_before_isolated_copy_stage = stage_authorities
_before_isolated_copy_qualified = qualified_paths


def issued_v7_branch(branch):
    return branch in (ISOLATED_COPY_ISSUER, ISOLATED_COPY_PRODUCT) or _before_isolated_copy_branch(branch)


def isolated_copy_present(root):
    return any(os.path.lexists(root / path) for path in ISOLATED_COPY_ADDITIONS)


def isolated_copy_prefix(root):
    if not safe(root, INVITATION_READBACK_WRAPPER):
        raise ValueError("Missing or unsafe isolated-copy checker")
    source = (root / INVITATION_READBACK_WRAPPER).read_bytes()
    if ISOLATED_COPY_MARKER not in source:
        return None
    declaration = ('ISOLATED_COPY_CHECKER_SHA = "' + ISOLATED_COPY_CHECKER_SHA + '"').encode()
    normalized = declaration.replace(ISOLATED_COPY_CHECKER_SHA.encode(), b"0" * 64)
    prior = source.partition(ISOLATED_COPY_MARKER)[0]
    if (source.count(ISOLATED_COPY_MARKER) != 1 or source.count(declaration) != 1
            or hashlib.sha256(prior).hexdigest() != ISOLATED_COPY_PRIOR_CHECKER
            or hashlib.sha256(source.replace(declaration, normalized, 1)).hexdigest()
            != ISOLATED_COPY_CHECKER_SHA):
        raise ValueError("Isolated-copy checker or PR205 predecessor differs")
    return prior


def historical_fixture_packet(root):
    prior = isolated_copy_prefix(root)
    if prior is None:
        return _before_isolated_copy_fixture_packet(root)
    for path in HISTORICAL_FIXTURE_PATHS:
        if not safe(root, path) or (root / path).stat().st_mode & 0o111:
            raise ValueError("Missing or unsafe historical fixture: " + path)
    for path, expected in HISTORICAL_FIXTURE_TEST_DIGESTS.items():
        if hashlib.sha256((root / path).read_bytes()).hexdigest() != expected:
            raise ValueError("Historical fixture correction test bytes differ: " + path)
    return prior.partition(HISTORICAL_FIXTURE_MARKER)[0]


def isolated_copy_state(root, readback, metadata, raw):
    """Authenticate actual scoped trees before offering a historical view."""
    readback["require_checkout"](root, metadata)
    git, ref = metadata["git"], metadata["ref"]
    ancestor, changed, matches = metadata["ancestor"], metadata["changed"], metadata["matches_commit"]
    parents, first_touch = readback["parents"], readback["first_touch"]
    base = ISOLATED_COPY_BASE
    main, head = ref(root, metadata["MAIN"]), ref(root, "HEAD")
    if (ref(root, base + "^{tree}") != ISOLATED_COPY_BASE_TREE
            or parents(root, git, base) != [SIGNEDIN_PRODUCT_PARENT, SIGNEDIN_PR205_HEAD]
            or not metadata["owner_merge"](root, base, SIGNEDIN_PRODUCT, SIGNEDIN_PATHS)
            or not ancestor(root, base, main) or not ancestor(root, main, head)):
        raise ValueError("Isolated-copy scope requires the actual protected PR205 release")
    if isolated_copy_prefix(root) is None:
        raise ValueError("Isolated-copy checker hook is absent")
    for path in ISOLATED_COPY_PACKET | ISOLATED_COPY_PRODUCT_PATHS:
        if not safe(root, path) or (root / path).stat().st_mode & 0o111:
            raise ValueError("Missing or unsafe isolated-copy file: " + path)
    for path, expected in ISOLATED_COPY_PINS.items():
        if hashlib.sha256((root / path).read_bytes()).hexdigest() != expected:
            raise ValueError("Isolated-copy issuance packet differs: " + path)
    issuer = first_touch(root, metadata, base, main, ISOLATED_COPY_PACKET)
    product, physical = None, None
    guarded = ISOLATED_COPY_PACKET | ISOLATED_COPY_PRODUCT_PATHS
    if not issuer:
        if main != base or not docs_checkout_candidate(
            root, readback, metadata, raw, main, ISOLATED_COPY_ISSUER, ISOLATED_COPY_PACKET
        ):
            raise ValueError("Isolated-copy issuance requires its clean three-file PR205 child")
        physical = ISOLATED_COPY_ISSUER
    else:
        if (parents(root, git, issuer)[0] != base
                or not metadata["owner_merge"](root, issuer, ISOLATED_COPY_ISSUER, ISOLATED_COPY_PACKET)
                or first_touch(root, metadata, issuer, main, ISOLATED_COPY_PACKET)
                or not all(matches(root, ISOLATED_COPY_PACKET, commit, raw) for commit in (issuer, main, head))):
            raise ValueError("Isolated-copy issuance requires its ordinary merge and continued exact packet")
        product = first_touch(root, metadata, issuer, main, ISOLATED_COPY_PRODUCT_PATHS)
        if product:
            if (not metadata["owner_merge"](root, product, ISOLATED_COPY_PRODUCT, ISOLATED_COPY_PRODUCT_PATHS)
                    or first_touch(root, metadata, product, main, ISOLATED_COPY_PRODUCT_PATHS)
                    or not matches(root, ISOLATED_COPY_PRODUCT_PATHS, product, raw)):
                raise ValueError("Isolated-copy product requires its ordinary seven-file merge")
        if first_touch(root, metadata, main, head, guarded):
            if product or not docs_checkout_candidate(
                root, readback, metadata, raw, main, ISOLATED_COPY_PRODUCT, ISOLATED_COPY_PRODUCT_PATHS
            ):
                raise ValueError("Isolated-copy product requires its exact issued candidate")
            physical = ISOLATED_COPY_PRODUCT
        if not matches(root, ISOLATED_COPY_PRODUCT_PATHS, head, raw):
            raise ValueError("Working isolated-copy product entries differ from Git")
    return main, head, issuer, product, physical


SIGNEDIN_PRODUCT_PARENT = "eff8d2274519c59b10885d53b9726703483ab9f2"
SIGNEDIN_PR205_HEAD = "84395be12a056a443ec502b7f92404e2b27d815e"


def checked_isolated_copy_state(root):
    def verify():
        readback, metadata, old = _before_isolated_copy_sources(root)
        return isolated_copy_state(root, readback, metadata, old["raw"])

    return historical_fixture_proof(root, "isolated-copy", verify)


def _v10_previous_sources(root):
    readback, metadata, old = _before_isolated_copy_sources(root)
    if not isolated_copy_present(root) or not os.path.lexists(root / ".git"):
        return readback, metadata, old
    main, head, issuer, product, physical = checked_isolated_copy_state(root)
    git, ref, changed = metadata["git"], metadata["ref"], metadata["changed"]
    wrapper = frozenset({INVITATION_READBACK_WRAPPER})

    # Only transitions already authenticated by isolated_copy_state contribute
    # an overlay. Ordinary intervening releases inherit the same proved bytes.
    projected = {}
    paths = wrapper
    if issuer:
        through_main = git(
            root, "rev-list", "--first-parent", "--reverse", issuer + ".." + main,
        ).decode().splitlines()
        for revision in (issuer, *through_main):
            if revision == product:
                paths = paths | ISOLATED_COPY_PRODUCT_PATHS
            projected[revision] = paths
    projected[head] = (paths | ISOLATED_COPY_PRODUCT_PATHS
                       if physical == ISOLATED_COPY_PRODUCT else paths)

    def overlay(revision):
        if not re.fullmatch(r"[0-9a-f]{40}", revision):
            revision = ref(root, revision)
        return projected.get(revision, frozenset())

    def prior_raw(origin, path):
        if path in projected[head]:
            return historical_fixture_proof(
                root, "isolated-copy preimage " + path,
                lambda: git(origin, "show", ISOLATED_COPY_BASE + ":" + path),
            )
        return old["raw"](origin, path)

    def prior_changed(origin, lower, upper):
        delta = changed(origin, lower, upper)
        earlier, later = overlay(lower), overlay(upper)
        # Both projected sides have the same immutable PR205 preimage.
        delta -= earlier & later
        for paths, start, finish in (
            (earlier - later, ISOLATED_COPY_BASE, upper),
            (later - earlier, lower, ISOLATED_COPY_BASE),
        ):
            if paths:
                delta = (delta - paths) | (changed(origin, start, finish) & paths)
        return delta

    def prior_matches(origin, paths, revision, raw):
        restored = paths & overlay(revision)
        return (metadata["matches_commit"](origin, restored, ISOLATED_COPY_BASE, raw)
                and metadata["matches_commit"](origin, paths - restored, revision, raw))

    def entries(origin, sources, revision, paths):
        restored = paths & overlay(revision)
        if not restored:
            return readback["entries"](origin, sources, revision, paths)
        earlier = readback["entries"](origin, sources, ISOLATED_COPY_BASE, restored)
        current = readback["entries"](origin, sources, revision, paths - restored) if paths - restored else b""
        rows = (earlier + current).split(b"\0")[:-1]
        return b"".join(row + b"\0" for row in sorted(rows, key=lambda row: row.split(b"\t", 1)[1]))

    return (
        dict(readback, entries=entries),
        dict(metadata, changed=prior_changed, matches_commit=prior_matches),
        dict(old, raw=prior_raw),
    )


@historical_fixture_invocation
def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    selected = branch in (ISOLATED_COPY_ISSUER, ISOLATED_COPY_PRODUCT)
    if not isolated_copy_present(root):
        if selected:
            return (), ["Isolated-copy scope has not been issued"]
        return _before_isolated_copy_stage(root, catalog, schema_errors, task_errors, identity, branch, paths)
    try:
        if isolated_copy_prefix(root) is None:
            raise ValueError("Isolated-copy checker hook is absent")
        for path, expected in ISOLATED_COPY_PINS.items():
            if (not safe(root, path) or (root / path).stat().st_mode & 0o111
                    or hashlib.sha256((root / path).read_bytes()).hexdigest() != expected):
                raise ValueError("Missing, unsafe or changed isolated-copy issuance file: " + path)
        task = json.loads((root / ISOLATED_COPY_TASK).read_bytes())
        source = json.loads((root / V10_SOURCE).read_bytes())
        schema = json.loads((root / "contracts/engineering/task-contract.schema.json").read_bytes())
        if (schema_errors(schema, task) or task_errors(task, catalog, source)
                or (task["task_id"], task["assigned_agent"], task["execution_id"],
                    task["base_commit"], task["branch"]) != (
                    REPORT_DOCS_ISSUE, "APBRA-DEVOPS", ISOLATED_COPY_EXECUTION,
                    ISOLATED_COPY_BASE, ISOLATED_COPY_PRODUCT,
                ) or not ready(task) or frozenset(task["allowed_paths"]) != ISOLATED_COPY_PRODUCT_PATHS
                or len(task["allowed_paths"]) != len(ISOLATED_COPY_PRODUCT_PATHS)):
            raise ValueError("Isolated-copy task and accepted scope differ")
        active_checkout = os.path.lexists(root / ".git")
        if active_checkout:
            main, _, _, product, physical = checked_isolated_copy_state(root)
        else:
            main, product, physical = ISOLATED_COPY_BASE, None, None
        expected = ISOLATED_COPY_PACKET if branch == ISOLATED_COPY_ISSUER else ISOLATED_COPY_PRODUCT_PATHS
        if selected and (identity != REPORT_DOCS_ISSUE or paths != expected or physical != branch):
            raise ValueError("Isolated-copy scope requires its exact identity, path set and physical branch")
        if not selected and paths and paths & ISOLATED_COPY_ADDITIONS:
            raise ValueError("Isolated-copy issuance files require their selected branch")
        authorities, faults = _before_isolated_copy_stage(
            root, catalog, schema_errors, task_errors, identity, None if selected else branch,
            None if selected else paths,
        )
        issuer = dict(task, branch=ISOLATED_COPY_ISSUER, execution_id=ISOLATED_COPY_EXECUTION + "-ISSUANCE",
                      allowed_paths=sorted(ISOLATED_COPY_PACKET),
                      restricted_paths=["apps/**", "docs/**", ".github/**", "infra/**", ".env*", "local-data/**"])
        authorities += ((issuer, ISOLATED_COPY_PACKET),)
        if product or physical == ISOLATED_COPY_PRODUCT:
            authorities += ((dict(task, base_commit=main), ISOLATED_COPY_PRODUCT_PATHS),)
        return authorities, faults
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        return (), ["APBRA-160 isolated copy denied: " + str(error)]


@historical_fixture_invocation
def qualified_paths(root, checker, identity, branch, paths, overlap, candidate):
    if (identity == REPORT_DOCS_ISSUE and branch == ISOLATED_COPY_PRODUCT
            and paths == ISOLATED_COPY_PRODUCT_PATHS and set(overlap) <= ISOLATED_COPY_PRODUCT_PATHS
            and isolated_copy_present(root) and checked_isolated_copy_state(root)[4] == branch):
        return set(overlap)
    return _before_isolated_copy_qualified(root, checker, identity, branch, paths, overlap, candidate)

# APBRA-160 bind the isolated-copy receiver history to its immutable fixture.
COPY_FIXTURE_MARKER = b"\n# APBRA-160 bind the isolated-copy receiver history to its immutable fixture.\n"
COPY_FIXTURE_BASE = "c5e7afe58640d68dc214aa9ed9230267ca7c7303"
COPY_FIXTURE_BASE_TREE = "8656c796e94eeaea2ed5cf1b5913c1191c2943af"
COPY_FIXTURE_ISSUER_HEAD = "5e88db5de7041646d88f2e026a35f1e52cc40c03"
COPY_FIXTURE_BRANCH = "agent/APBRA-DEVOPS/APBRA-160-isolated-copy-fixture-correction"
COPY_FIXTURE_PATHS = frozenset({INVITATION_READBACK_WRAPPER, HISTORICAL_FIXTURE_RECEIVER_TEST})
COPY_FIXTURE_PREVIOUS_CHECKER_SHA = "e162240f7a7bbf5bbb09e284d641b65b9c748dd2dd6dad0fd13f72f8b0fa6731"
COPY_FIXTURE_CHECKER_SHA = "9d96381f8693b910ae5089e3a15c31e8240f9113b2fecd4d85afc95eb08092ca"
COPY_FIXTURE_TEST_SHA = "830511770802f7d3caed99ddc6c7096936f690f47b8b7ba66ed7bfb852a506c9"
COPY_FIXTURE_RECEIVER = "apps/api/src/apbra_api/foundry_memory_handoff.py"
COPY_FIXTURE_RETAINED_RECEIVER_SHA = "130971426cc3f64552f52f898459b7022f32a3aec1d2b7b97c0cbe9c948cc31d"
_before_copy_fixture_sources = _before_isolated_copy_sources
_before_copy_fixture_prefix = isolated_copy_prefix
_before_copy_fixture_packet = historical_fixture_packet
_before_copy_fixture_branch = issued_v7_branch
_before_copy_fixture_stage = stage_authorities


def issued_v7_branch(branch):
    return branch == COPY_FIXTURE_BRANCH or _before_copy_fixture_branch(branch)


def copy_fixture_prefix(root):
    if not safe(root, INVITATION_READBACK_WRAPPER):
        raise ValueError("Missing or unsafe isolated-copy fixture checker")
    source = (root / INVITATION_READBACK_WRAPPER).read_bytes()
    if COPY_FIXTURE_MARKER not in source:
        return None
    declaration = ('COPY_FIXTURE_CHECKER_SHA = "' + COPY_FIXTURE_CHECKER_SHA + '"').encode()
    normalized = declaration.replace(COPY_FIXTURE_CHECKER_SHA.encode(), b"0" * 64)
    prior = source.partition(COPY_FIXTURE_MARKER)[0]
    if (source.count(COPY_FIXTURE_MARKER) != 1 or source.count(declaration) != 1
            or hashlib.sha256(prior).hexdigest() != COPY_FIXTURE_PREVIOUS_CHECKER_SHA
            or hashlib.sha256(source.replace(declaration, normalized, 1)).hexdigest()
            != COPY_FIXTURE_CHECKER_SHA):
        raise ValueError("Isolated-copy fixture checker or retained PR206 checker bytes differ")
    return prior


def isolated_copy_prefix(root):
    prior = historical_fixture_proof(root, "copy-fixture-prefix", lambda: copy_fixture_prefix(root))
    if prior is None:
        return _before_copy_fixture_prefix(root)
    return prior.partition(ISOLATED_COPY_MARKER)[0]


def copy_fixture_state(root):
    """Authenticate the physical two-file transition before projecting any older bytes."""
    def verify():
        prior = historical_fixture_proof(root, "copy-fixture-prefix", lambda: copy_fixture_prefix(root))
        if prior is None or not os.path.lexists(root / ".git"):
            return None
        readback, metadata, old = _before_copy_fixture_sources(root)
        readback["require_checkout"](root, metadata)
        git, ref, ancestor = metadata["git"], metadata["ref"], metadata["ancestor"]
        try:
            ref(root, COPY_FIXTURE_BASE + "^{commit}")
        except subprocess.CalledProcessError:
            # Immutable fixtures for the earlier stages do not contain PR206.
            return None
        main, head = ref(root, metadata["MAIN"]), ref(root, "HEAD")
        if not any(ancestor(root, COPY_FIXTURE_BASE, revision) for revision in (main, head)):
            return None
        parents = readback["parents"]
        if (ref(root, COPY_FIXTURE_BASE + "^{tree}") != COPY_FIXTURE_BASE_TREE
                or parents(root, git, COPY_FIXTURE_BASE) != [ISOLATED_COPY_BASE, COPY_FIXTURE_ISSUER_HEAD]
                or not metadata["owner_merge"](root, COPY_FIXTURE_BASE,
                                               ISOLATED_COPY_ISSUER, ISOLATED_COPY_PACKET)
                or not ancestor(root, COPY_FIXTURE_BASE, main) or not ancestor(root, main, head)):
            raise ValueError("Isolated-copy fixture correction requires actual protected PR206 history")
        expected = {
            INVITATION_READBACK_WRAPPER: COPY_FIXTURE_PREVIOUS_CHECKER_SHA,
            HISTORICAL_FIXTURE_RECEIVER_TEST: HISTORICAL_FIXTURE_TEST_DIGESTS[HISTORICAL_FIXTURE_RECEIVER_TEST],
        }
        preimages = {path: git(root, "show", COPY_FIXTURE_BASE + ":" + path) for path in COPY_FIXTURE_PATHS}
        if (not all(safe(root, path) and not (root / path).stat().st_mode & 0o111
                    for path in COPY_FIXTURE_PATHS)
                or any(hashlib.sha256(content).hexdigest() != expected[path]
                       for path, content in preimages.items())
                or hashlib.sha256(old["raw"](root, HISTORICAL_FIXTURE_RECEIVER_TEST)).hexdigest()
                != COPY_FIXTURE_TEST_SHA):
            raise ValueError("Isolated-copy fixture packet or protected predecessor differs")
        if main == COPY_FIXTURE_BASE:
            if not docs_checkout_candidate(root, readback, metadata, old["raw"], main,
                                           COPY_FIXTURE_BRANCH, COPY_FIXTURE_PATHS):
                raise ValueError("Isolated-copy fixture correction requires its clean two-file candidate")
            return main, head, None, preimages, frozenset({head})
        first_touch = readback["first_touch"]
        release = first_touch(root, metadata, COPY_FIXTURE_BASE, main, COPY_FIXTURE_PATHS)
        if (not release or parents(root, git, release)[0] != COPY_FIXTURE_BASE
                or not metadata["owner_merge"](root, release, COPY_FIXTURE_BRANCH, COPY_FIXTURE_PATHS)
                or first_touch(root, metadata, release, main, COPY_FIXTURE_PATHS)
                or first_touch(root, metadata, main, head, COPY_FIXTURE_PATHS)
                or not all(metadata["matches_commit"](root, COPY_FIXTURE_PATHS, revision, old["raw"])
                           for revision in {release, main, head})):
            raise ValueError("Isolated-copy fixture correction requires its ordinary merge and exact entries")
        successors = git(root, "rev-list", "--first-parent", release + ".." + main).decode().split()
        return main, head, release, preimages, frozenset({release, head, *successors})

    return historical_fixture_proof(root, "copy-fixture-correction", verify)


def _before_isolated_copy_sources(root):
    readback, metadata, old = _before_copy_fixture_sources(root)
    proof = copy_fixture_state(root)
    if proof is None:
        return readback, metadata, old
    _, _, _, preimages, successors = proof
    ref, changed, matches = metadata["ref"], metadata["changed"], metadata["matches_commit"]

    def affected(origin, revision):
        return origin == root and ref(origin, revision) in successors

    def historical_raw(origin, path):
        if origin == root and path in preimages:
            return preimages[path]
        return old["raw"](origin, path)

    def historical_changed(origin, lower, upper):
        delta = changed(origin, lower, upper)
        if affected(origin, lower):
            delta -= COPY_FIXTURE_PATHS
            if not affected(origin, upper):
                delta |= changed(origin, COPY_FIXTURE_BASE, upper) & COPY_FIXTURE_PATHS
        elif affected(origin, upper):
            delta = (delta - COPY_FIXTURE_PATHS) | (changed(origin, lower, COPY_FIXTURE_BASE) & COPY_FIXTURE_PATHS)
        return delta

    def historical_matches(origin, paths, revision, raw):
        restored = paths & COPY_FIXTURE_PATHS if affected(origin, revision) else frozenset()
        return (matches(origin, restored, COPY_FIXTURE_BASE, raw)
                and matches(origin, paths - restored, revision, raw))

    def historical_entries(origin, sources, revision, paths):
        entries = readback["entries"]
        restored = paths & COPY_FIXTURE_PATHS if affected(origin, revision) else frozenset()
        if not restored:
            return entries(origin, sources, revision, paths)
        earlier = entries(origin, sources, COPY_FIXTURE_BASE, restored)
        current = entries(origin, sources, revision, paths - restored) if paths - restored else b""
        rows = (earlier + current).split(b"\0")[:-1]
        return b"".join(row + b"\0" for row in sorted(rows, key=lambda row: row.split(b"\t", 1)[1]))

    return (dict(readback, entries=historical_entries),
            dict(metadata, changed=historical_changed, matches_commit=historical_matches),
            dict(old, raw=historical_raw))


def historical_fixture_packet(root):
    proof = copy_fixture_state(root)
    preimages = {}
    digests = HISTORICAL_FIXTURE_TEST_DIGESTS
    if proof is None:
        if os.path.lexists(root / ".git") or copy_fixture_prefix(root) is None:
            return _before_copy_fixture_packet(root)
        # Earlier schema tests copy today's files into static directories. They
        # can validate the exact corrected bytes but gain no Git authority.
        digests = dict(digests, **{HISTORICAL_FIXTURE_RECEIVER_TEST: COPY_FIXTURE_TEST_SHA})
    else:
        preimages = proof[3]
    prior = isolated_copy_prefix(root)
    for path in HISTORICAL_FIXTURE_PATHS:
        if not safe(root, path) or (root / path).stat().st_mode & 0o111:
            raise ValueError("Missing or unsafe historical fixture: " + path)
    for path, expected in digests.items():
        data = preimages[path] if path in preimages else parallel_test_bytes(root, path)
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("Historical fixture correction test bytes differ: " + path)
    return prior.partition(HISTORICAL_FIXTURE_MARKER)[0]


@historical_fixture_invocation
def verify_isolated_copy_receiver_fixture(root, receiver):
    """Let the shared historical inverse use PR205 only for the retained product receiver."""
    path = root / COPY_FIXTURE_RECEIVER
    if (receiver.resolve() != path.resolve() or receiver.is_symlink()
            or not safe(root, COPY_FIXTURE_RECEIVER)
            or hashlib.sha256(path.read_bytes()).hexdigest() != COPY_FIXTURE_RETAINED_RECEIVER_SHA):
        raise ValueError("Unrecognized physical isolated-copy receiver bytes")
    proof = copy_fixture_state(root)
    if proof is None or proof[2] is None:
        raise ValueError("Isolated-copy receiver fixture requires its ordinary correction merge")
    _, _, _, released, physical = checked_isolated_copy_state(root)
    if not released and physical != ISOLATED_COPY_PRODUCT:
        raise ValueError("Isolated-copy receiver fixture requires the exact issued product checkout")


@historical_fixture_invocation
def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    if branch != COPY_FIXTURE_BRANCH:
        return _before_copy_fixture_stage(root, catalog, schema_errors, task_errors, identity, branch, paths)
    try:
        proof = copy_fixture_state(root)
        if identity != REPORT_DOCS_ISSUE or paths != COPY_FIXTURE_PATHS or proof is None or proof[2]:
            raise ValueError("Isolated-copy fixture correction requires its exact identity, paths and candidate")
        authorities, faults = _before_copy_fixture_stage(
            root, catalog, schema_errors, task_errors, identity, None, None,
        )
        task = dict(
            json.loads((root / ISOLATED_COPY_TASK).read_bytes()),
            branch=COPY_FIXTURE_BRANCH, base_commit=COPY_FIXTURE_BASE,
            execution_id="APBRA-160-20261202-ISOLATED-COPY-FIXTURE-CORRECTION",
            objective="Preserve the immutable receiver history while qualifying the issued isolated copy.",
            allowed_paths=sorted(COPY_FIXTURE_PATHS),
            restricted_paths=[".github/**", "docs/**", "tasks/**", "infra/**", "packages/**", "workers/**",
                              ".env*", "**/.env", "local-data/**"],
            actual_authenticated_actor="Codex through GitHub haseebulhaque (30074430), APBRA-DEVOPS 0.1.",
        )
        return authorities + ((task, COPY_FIXTURE_PATHS),), faults
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        return (), ["APBRA-160 isolated-copy fixture denied: " + str(error)]

# APBRA-85 preserve the frozen invitation after the signed-in Foundry release.
ORDER_MARKER = b"\n# APBRA-85 preserve the frozen invitation after the signed-in Foundry release.\n"
ORDER_BASE = "e012351b34b49518319025207fa1a3a53fbf9afb"
ORDER_PRIOR_HEAD = "8a41a59e2a67e0c78831957eb3a6a4057de6d30f"
ORDER_FIRST_DRAFT = "6c2a4a41a61137147088c47c0934161fe601e151"
ORDER_FIRST_TREE = "c766d3d12eef37651977cda928441167ea17cde0"
ORDER_PRIOR_TREE = "04aaa75165def346b3a97bbf77f4bbaf00e2c959"
ORDER_PRIOR_CHECKER = "6c3da6bb86a4106e7b3896ac54a800f0db1c573d42f623d8230f29a2810e427b"
ORDER_CHECKER_SHA = "dd942fa59451b48eb268aaa2bc529ced685f66897dfec0871b4120bbf0563c49"
ORDER_BRANCH = "agent/APBRA-DEVOPS/APBRA-85-post-foundry-invitation-release"
ORDER_TASK = "tasks/APBRA-85-post-foundry-invitation-release.json"
ORDER_TEST = "tests/bootstrap/test_post_foundry_invitation_release.py"
ORDER_PACKET = frozenset({INVITATION_READBACK_WRAPPER, ORDER_TASK, ORDER_TEST})
ORDER_DIGESTS = {
	ORDER_TASK: "22a34e0a798d88f172844d8c7eb889871d0cca5464fdab4e625b5fa125dd9bc5",
	ORDER_TEST: "ac1d2abdd523e6834f3d1c3a972d1a02871afcaad4f3566ab7b056bb89d8f00b",
}
ORDER_SERVER_MODULE_BLOB = "85264581df34b31bf486d70ed917abdf901da6c7"
ORDER_CLIENT_MODULE_BLOB = "eebfc7f0458c3ce158922ec1d3a1cb37875e6bc4"
ORDER_COMPOSED = {
	"apps/api/src/apbra_api/api.py": ORDER_SERVER_MODULE_BLOB,
	"apps/web/src/api.ts": ORDER_CLIENT_MODULE_BLOB,
}
_order_previous_branch = issued_v7_branch
_order_previous_prefix = copy_fixture_prefix
_order_previous_sources = _before_copy_fixture_sources
_order_previous_copy_state = copy_fixture_state
_order_previous_pager_head = pager_invitation_head
_order_previous_signedin = _prior_signedin_state_for_pager
_order_previous_context = invitation_readback_context
_order_previous_stage = stage_authorities


def order_prefix(root):
	if not safe(root, INVITATION_READBACK_WRAPPER):
		raise ValueError("Unsafe invitation-order checker")
	data = (root / INVITATION_READBACK_WRAPPER).read_bytes()
	if ORDER_MARKER not in data:
		return None
	prefix, _, _ = data.partition(ORDER_MARKER)
	declaration = ('ORDER_CHECKER_SHA = "' + ORDER_CHECKER_SHA + '"').encode()
	normalized = declaration.replace(ORDER_CHECKER_SHA.encode(), b"0" * 64)
	if (data.count(ORDER_MARKER) != 1 or data.count(declaration) != 1
			or hashlib.sha256(prefix).hexdigest() != ORDER_PRIOR_CHECKER
			or hashlib.sha256(data.replace(declaration, normalized, 1)).hexdigest() != ORDER_CHECKER_SHA):
		raise ValueError("Invitation-order checker or its PR207 predecessor differs")
	return prefix


def copy_fixture_prefix(root):
	prefix = historical_fixture_proof(root, "invitation-order-prefix", lambda: order_prefix(root))
	return _order_previous_prefix(root) if prefix is None else prefix.partition(COPY_FIXTURE_MARKER)[0]


def issued_v7_branch(branch):
	return branch == ORDER_BRANCH or _order_previous_branch(branch)


def order_git_inputs(root):
	# These are the unprojected, pinned readers from the prior release. Only
	# after they prove the physical checkout do older validators see preimages.
	import runpy
	packet = ((INVITATION_READBACK_HELPER, INVITATION_READBACK_HELPER_SHA),
			  (METADATA_SCOPE_HELPER, INVITATION_READBACK_METADATA_SHA))
	modules = []
	for name, digest in packet:
		if not safe(root, name) or hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
			raise ValueError("Unrecognised predecessor reader: " + name)
		modules.append(runpy.run_path(root / name))
	return modules


def order_rows(reader, root, metadata, revision, names):
	if not names:
		return {}
	raw = reader["entries"](root, metadata, revision, frozenset(names))
	return {path.decode(): row for row, path in
			(entry.split(b"\t", 1) for entry in raw.split(b"\0") if entry)}


def order_frozen(root, reader, metadata, base, child, scope):
	git, ref, delta = metadata["git"], metadata["ref"], metadata["changed"]
	frozen, original = reader["FROZEN"], reader["FROZEN_PARENT"]
	parents = reader["parents"]
	if (ref(root, frozen + "^{tree}") != reader["FROZEN_TREE"]
			or parents(root, git, frozen) != [original] or parents(root, git, child) != [frozen, base]
			or git(root, "merge-base", frozen, base).decode().strip() != original
			or len(scope) != 28 or delta(root, original, frozen) != scope or delta(root, base, child) != scope):
		raise ValueError("Invitation order requires the original frozen parent, exact refresh and 28-file scope")
	expected = order_rows(reader, root, metadata, frozen, scope)
	shared = set(ORDER_COMPOSED)
	style = pager_style(root, metadata, base)
	if style not in {PAGER_BEFORE, PAGER_AFTER}:
		raise ValueError("Unregistered stylesheet prior to invitation")
	if style == PAGER_AFTER:
		shared.add(PAGER_CSS)
		expected[PAGER_CSS] = ("100644 blob " + INVITE_AFTER).encode()
	if (delta(root, original, base) & scope != shared
			or set(expected) != scope or any(not row.startswith(b"100644 blob ") for row in expected.values())):
		raise ValueError("Unexpected overlap with frozen invitation sources")
	expected.update({path: ("100644 blob " + oid).encode() for path, oid in ORDER_COMPOSED.items()})
	if order_rows(reader, root, metadata, child, scope) != expected:
		raise ValueError("Working invitation composition differs from its exact registered modes and bytes")


def order_invitation_candidate(root, reader, metadata, main, head, scope):
	git, ref = metadata["git"], metadata["ref"]
	attached = git(root, "branch", "--show-current").decode().strip()
	branch = reader["INVITATION_BRANCH"]
	if not reader["actual_branch"](root, metadata, branch):
		raise ValueError("Invitation proposal requires its original branch")
	if attached:
		if (attached != branch or os.environ.get("PR_HEAD_SHA") not in (None, "", head)
				or os.environ.get("GITHUB_BASE_REF") not in (None, "", "main")):
			raise ValueError("Incorrect attached invitation checkout")
		child = head
	else:
		child = os.environ.get("PR_HEAD_SHA", "")
		if (not re.fullmatch(r"[0-9a-f]{40}", child) or reader["parents"](root, git, head) != [main, child]
				or ref(root, head + "^{tree}") != ref(root, child + "^{tree}")):
			raise ValueError("Incorrect detached invitation checkout")
	order_frozen(root, reader, metadata, main, child, scope)
	return child


def order_followup(root, reader, metadata, base, child):
	"""Accept the corrective commit only on the retained first public PR208 submission."""
	git, ref = metadata["git"], metadata["ref"]
	parents, delta = reader["parents"], metadata["changed"]
	if parents(root, git, child) != [ORDER_FIRST_DRAFT]:
		return False
	return (base == ORDER_BASE and parents(root, git, ORDER_FIRST_DRAFT) == [base]
			and ref(root, ORDER_FIRST_DRAFT + "^{tree}") == ORDER_FIRST_TREE
			and delta(root, base, ORDER_FIRST_DRAFT) == ORDER_PACKET
			and delta(root, ORDER_FIRST_DRAFT, child) == {INVITATION_READBACK_WRAPPER, ORDER_TEST}
			and delta(root, base, child) == ORDER_PACKET)


def order_issuer_candidate(root, reader, metadata, raw, base, head):
	if docs_checkout_candidate(root, reader, metadata, raw, base, ORDER_BRANCH, ORDER_PACKET):
		return head
	git, ref = metadata["git"], metadata["ref"]
	if not reader["actual_branch"](root, metadata, ORDER_BRANCH):
		return False
	attached = git(root, "branch", "--show-current").decode().strip()
	if attached:
		if (attached != ORDER_BRANCH or os.environ.get("PR_HEAD_SHA") not in (None, "", head)
				or os.environ.get("GITHUB_BASE_REF") not in (None, "", "main")):
			return False
		child = head
	else:
		child = os.environ.get("PR_HEAD_SHA", "")
		if (not re.fullmatch(r"[0-9a-f]{40}", child) or reader["parents"](root, git, head) != [base, child]
				or ref(root, head + "^{tree}") != ref(root, child + "^{tree}")):
			return False
	return child if order_followup(root, reader, metadata, base, child) else None


def order_issuer_release(root, reader, metadata, revision, pair):
	if metadata["owner_merge"](root, revision, ORDER_BRANCH, ORDER_PACKET):
		return True
	if len(pair) != 2:
		return False
	base, child = pair
	git, ref = metadata["git"], metadata["ref"]
	stamp = git(root, "show", "-s", "--format=%cn <%ce>%n%s", revision).decode().splitlines()
	return (stamp == ["GitHub <noreply@github.com>", "Merge pull request #208 from haseebulhaque/" + ORDER_BRANCH]
			and ref(root, revision + "^{tree}") == ref(root, child + "^{tree}")
			and order_followup(root, reader, metadata, base, child))


def order_physical_state(root):
	if not os.path.lexists(root / ".git"):
		return None
	# Older Git fixtures invoke today's validator against trees in which its file
	# did not exist. Establish their revision before requiring the new wrapper.
	histories = [subprocess.run(["git", "--no-replace-objects", "-C", str(root), "merge-base",
								 "--is-ancestor", ORDER_BASE, revision], stdout=subprocess.DEVNULL,
								stderr=subprocess.DEVNULL, timeout=10).returncode
				 for revision in ("refs/remotes/origin/main", "HEAD")]
	if all(code != 0 for code in histories):
		return None
	prefix = historical_fixture_proof(root, "invitation-order-prefix", lambda: order_prefix(root))
	if prefix is None:
		return None
	reader, metadata = order_git_inputs(root)
	reader["require_checkout"](root, metadata)
	git, ref, delta = metadata["git"], metadata["ref"], metadata["changed"]
	parents, ancestor = reader["parents"], metadata["ancestor"]
	main, head = ref(root, metadata["MAIN"]), ref(root, "HEAD")
	if (parents(root, git, ORDER_BASE) != [COPY_FIXTURE_BASE, ORDER_PRIOR_HEAD]
			or ref(root, ORDER_BASE + "^{tree}") != ORDER_PRIOR_TREE
			or not metadata["owner_merge"](root, ORDER_BASE, COPY_FIXTURE_BRANCH, COPY_FIXTURE_PATHS)
			or not ancestor(root, ORDER_BASE, main) or not ancestor(root, main, head)):
		raise ValueError("Invitation order lacks the actual ordinary PR207 anchor")
	if git(root, "status", "--porcelain", "--untracked-files=all", "-z"):
		raise ValueError("Invitation-order proof requires a clean working tree")
	for path, digest in ORDER_DIGESTS.items():
		if (not safe(root, path) or (root / path).stat().st_mode & 0o111
				or hashlib.sha256((root / path).read_bytes()).hexdigest() != digest):
			raise ValueError("Invalid invitation-order governance input: " + path)

	modules, faults = finite_modules(root)
	invitation = next((module for module in modules if module["KEY"] == "184"), None)
	if faults or not invitation or len(invitation["G"]) != 9:
		raise ValueError("Missing original invitation authority")
	scope = invitation["P"]
	guarded = (invitation["G"] | scope | ORDER_PACKET | COPY_FIXTURE_PATHS | ISOLATED_COPY_PACKET
			   | ISOLATED_COPY_PRODUCT_PATHS | SIGNEDIN_PACKET | SIGNEDIN_PATHS | PAGER_PATHS
			   | HISTORICAL_FIXTURE_PATHS | V10_REGISTRATION | V10_ISSUANCE_PATHS | V10_RESERVED | reader["SCOPE"])
	if scope & ISOLATED_COPY_PRODUCT_PATHS or scope & SIGNEDIN_PATHS != set(ORDER_COMPOSED):
		raise ValueError("Invitation and independent product overlap differs")
	raw = lambda checkout, name: (checkout / name).read_bytes()
	issuer = release = prior = child = isolated = pager = None
	historical = set()
	for revision in git(root, "rev-list", "--first-parent", "--reverse", ORDER_BASE + ".." + main).decode().split():
		pair = parents(root, git, revision)
		base = pair[0]
		changed = delta(root, base, revision)
		if changed == ORDER_PACKET and issuer is None and base == ORDER_BASE:
			if not order_issuer_release(root, reader, metadata, revision, pair):
				raise ValueError("Invitation-order governance requires its ordinary protected-main merge")
			issuer = revision
		elif changed == scope and issuer and release is None and len(pair) == 2:
			subject = "Merge pull request #185 from haseebulhaque/" + reader["INVITATION_BRANCH"]
			if (git(root, "show", "-s", "--format=%cn <%ce>%n%s", revision).decode().splitlines()
					!= ["GitHub <noreply@github.com>", subject]
					or ref(root, revision + "^{tree}") != ref(root, pair[1] + "^{tree}")):
				raise ValueError("Invitation release requires the original ordinary PR185 merge")
			order_frozen(root, reader, metadata, base, pair[1], scope)
			prior, release, child = base, revision, pair[1]
		elif changed == ISOLATED_COPY_PRODUCT_PATHS and isolated is None:
			if not metadata["owner_merge"](root, revision, ISOLATED_COPY_PRODUCT, ISOLATED_COPY_PRODUCT_PATHS):
				raise ValueError("Independent isolated-copy changes require their issued ordinary release")
			isolated = revision
		elif changed == PAGER_STYLE and pager is None:
			if (not metadata["owner_merge"](root, revision, PAGER_PRODUCT, PAGER_STYLE)
					or pager_style(root, metadata, revision) != (INVITE_AFTER if release else PAGER_AFTER)):
				raise ValueError("Pagination changes require their exact issued ordinary release")
			pager = revision
		elif changed & guarded:
			raise ValueError("A released invitation or predecessor source changed outside its exact task")
		if issuer:
			historical.add(revision)

	selected = candidate = False
	proposed = delta(root, main, head)
	if not issuer:
		guarded_child = order_issuer_candidate(root, reader, metadata, raw, main, head) if main == ORDER_BASE else None
		if not guarded_child:
			raise ValueError("Invitation-order governance requires its exact PR207-based proposal")
		if parents(root, git, guarded_child) == [ORDER_FIRST_DRAFT]:
			# The original receiver walks every commit between main and HEAD.
			# Present the pre-PR208 wrapper at this one authenticated intermediate.
			historical.add(ORDER_FIRST_DRAFT)
		selected = True
	elif not metadata["matches_commit"](root, ORDER_PACKET, issuer, raw):
		raise ValueError("Invitation-order released governance packet differs")
	if not metadata["matches_commit"](root, ORDER_PACKET, head, raw):
		raise ValueError("Invitation-order physical packet differs")

	if issuer and proposed == scope and not release:
		child = order_invitation_candidate(root, reader, metadata, main, head, scope)
		prior, candidate = main, True
	elif issuer and proposed & guarded:
		if (proposed == ISOLATED_COPY_PRODUCT_PATHS and not isolated
				and docs_checkout_candidate(root, reader, metadata, raw, main,
											ISOLATED_COPY_PRODUCT, ISOLATED_COPY_PRODUCT_PATHS)):
			pass
		elif (proposed == PAGER_STYLE and not pager and docs_checkout_candidate(
				root, reader, metadata, raw, main, PAGER_PRODUCT, PAGER_STYLE)
				and pager_style(root, metadata, head) == (INVITE_AFTER if release else PAGER_AFTER)):
			pass
		else:
			raise ValueError("Candidate changes protected invitation or predecessor files outside its task")
	if not selected and not metadata["matches_commit"](root, ORDER_PACKET, main, raw):
		raise ValueError("Invitation-order governance differs from protected main")
	if child and (release or candidate):
		expected = order_rows(reader, root, metadata, child, scope)
		if pager and release and ancestor(root, release, pager):
			expected[PAGER_CSS] = ("100644 blob " + INVITE_AFTER).encode()
		if proposed == PAGER_STYLE and release:
			expected[PAGER_CSS] = ("100644 blob " + INVITE_AFTER).encode()
		if (order_rows(reader, root, metadata, head, scope) != expected
				or not metadata["matches_commit"](root, scope, head, raw)):
			raise ValueError("Effective invitation source differs from its authenticated Git tree")
	historical.add(head)
	if child:
		historical.add(child)
	return dict(main=main, head=head, issuer=issuer, release=release, candidate=candidate, selected=selected,
				prior=prior, child=child, scope=scope, historical=historical, isolated=isolated, pager=pager)


def post_foundry_order_state(root):
	return historical_fixture_proof(root, "post-foundry invitation order", lambda: order_physical_state(root))


def _before_copy_fixture_sources(root):
	reader, metadata, old = _order_previous_sources(root)
	state = post_foundry_order_state(root)
	if state is None:
		return reader, metadata, old
	wrapper = {INVITATION_READBACK_WRAPPER}
	prior_bytes = metadata["git"](root, "show", ORDER_BASE + ":" + INVITATION_READBACK_WRAPPER)

	def covered(origin, revision):
		return origin == root and metadata["ref"](origin, revision) in state["historical"]

	def historical_raw(origin, path):
		return prior_bytes if origin == root and path in wrapper else old["raw"](origin, path)

	def historical_changed(origin, lower, upper):
		delta = metadata["changed"](origin, lower, upper)
		left, right = covered(origin, lower), covered(origin, upper)
		if left and right:
			delta -= wrapper
		elif left or right:
			before, after = (ORDER_BASE, upper) if left else (lower, ORDER_BASE)
			delta = (delta - wrapper) | (metadata["changed"](origin, before, after) & wrapper)
		return delta

	def historical_matches(origin, paths, revision, raw):
		restored = paths & wrapper if covered(origin, revision) else set()
		return (metadata["matches_commit"](origin, restored, ORDER_BASE, raw)
				and metadata["matches_commit"](origin, paths - restored, revision, raw))

	def historical_entries(origin, sources, revision, paths):
		rows = order_rows(reader, origin, sources, revision, paths)
		if paths & wrapper and covered(origin, revision):
			rows.update(order_rows(reader, origin, sources, ORDER_BASE, wrapper))
		return b"".join(rows[path] + b"\t" + path.encode() + b"\0" for path in sorted(rows))

	def historical_first(origin, sources, lower, upper, paths):
		interval = origin == root and (lower, upper) == (state["main"], state["head"])
		if (interval and state["selected"] and ORDER_FIRST_DRAFT in state["historical"]
				and paths in (HISTORICAL_FIXTURE_PATHS, COPY_FIXTURE_PATHS,
							  ISOLATED_COPY_PACKET | ISOLATED_COPY_PRODUCT_PATHS)
				and paths & ORDER_PACKET == wrapper
				and metadata["changed"](origin, lower, upper) & paths == wrapper):
			# Both physical steps have already been checked against the exact public
			# first commit. Their only overlap with these earlier packets is this checker.
			return None
		if (state["candidate"] and origin == root and (lower, upper) == (state["main"], state["head"])
				and paths in (COPY_FIXTURE_PATHS, ISOLATED_COPY_PACKET | ISOLATED_COPY_PRODUCT_PATHS)
				and not metadata["changed"](origin, lower, upper) & paths):
			# A non-rewritten PR185 refresh joins current main through its second parent.
			return None
		return reader["first_touch"](origin, sources, lower, upper, paths)

	return (dict(reader, entries=historical_entries, first_touch=historical_first),
			dict(metadata, changed=historical_changed, matches_commit=historical_matches),
			dict(old, raw=historical_raw))


def copy_fixture_state(root):
	proof = _order_previous_copy_state(root)
	order = post_foundry_order_state(root)
	if proof and order and ORDER_FIRST_DRAFT in order["historical"]:
		# The previous receiver projects the PR207 checker throughout its
		# successors. Its first-parent walk also sees our verified draft commit.
		main, head, release, preimages, successors = proof
		return main, head, release, preimages, successors | {ORDER_FIRST_DRAFT}
	return proof


def pager_invitation_head(root, metadata, reader, base, child, scope, approved_style):
	proof = post_foundry_order_state(root)
	if not proof or (base, child, scope) != (proof["prior"], proof["child"], proof["scope"]):
		return _order_previous_pager_head(root, metadata, reader, base, child, scope, approved_style)

	def historical_entries(origin, source, revision, paths):
		rows = order_rows(reader, origin, source, revision, paths)
		if origin == root and revision == child and paths == scope - PAGER_STYLE:
			rows.update(order_rows(reader, origin, source, reader["FROZEN"], ORDER_COMPOSED))
		return b"".join(rows[path] + b"\t" + path.encode() + b"\0" for path in sorted(rows))

	def historical_changed(origin, lower, upper):
		delta = metadata["changed"](origin, lower, upper)
		if origin == root and (lower, upper) == (base, child) and delta != scope:
			# Earlier stages can project a synthetic checkout and omit its
			# equivalent PR child. Keep every unrelated and every real change.
			possible = COPY_FIXTURE_PATHS | ISOLATED_COPY_PRODUCT_PATHS
			if not (delta ^ scope) <= possible:
				raise ValueError("Unregistered source in detached invitation projection")
			return set(scope)
		return delta

	return _order_previous_pager_head(root, dict(metadata, changed=historical_changed),
									  dict(reader, entries=historical_entries), base, child, scope, approved_style)


def _prior_signedin_state_for_pager(root, reader, metadata, raw):
	proof = post_foundry_order_state(root)
	if not proof or not proof["child"]:
		return _order_previous_signedin(root, reader, metadata, raw)
	before, transition = proof["prior"], proof["release"] or proof["head"]

	def historical_changed(origin, lower, upper):
		delta = metadata["changed"](origin, lower, upper)
		if origin == root and (lower, upper) == (before, transition) and delta == proof["scope"]:
			# This earlier validator checks the signed-in release independently.
			# The complete later invitation transition has already been proved.
			return set()
		return delta

	def historical_entries(origin, source, revision, paths):
		rows = order_rows(reader, origin, source, revision, paths)
		if (origin == root and source["ref"](origin, revision) == proof["head"] and paths == SIGNEDIN_PATHS):
			rows.update(order_rows(reader, origin, source, before, ORDER_COMPOSED))
		return b"".join(rows[path] + b"\t" + path.encode() + b"\0" for path in sorted(rows))

	return _order_previous_signedin(root, dict(reader, entries=historical_entries),
									dict(metadata, changed=historical_changed), raw)


def invitation_readback_context(root):
	reader, state, metadata, old = _order_previous_context(root)
	proof = post_foundry_order_state(root)
	if not proof or not proof["child"]:
		return reader, state, metadata, old
	signedin_parent = SIGNEDIN_PRODUCT_PARENT

	def historical(original, paths, previous, protected):
		earlier = reader["historical_with_invitation"](original, paths, previous, protected)
		if paths != proof["scope"] or previous != proof["prior"]:
			return earlier

		def files_match(origin, expected, ref=None):
			if origin != root or ref not in (None, metadata["MAIN"]):
				return earlier["files_match"](origin, expected, ref)
			shared = {name: digest for name, digest in expected.items() if name in ORDER_COMPOSED and name in protected}
			others = {name: digest for name, digest in expected.items() if name not in shared}
			return (earlier["files_match"](origin, others, ref)
					and original["files_match"](origin, shared, signedin_parent))

		return dict(earlier, files_match=files_match)

	def release_before(origin, source, registered, invitation, raw):
		if (not proof["release"] or origin != root or registered != state or registered[0] != proof["main"]
				or invitation.get("P") != proof["scope"] or invitation.get("B") != reader["INVITATION_BRANCH"]):
			return reader["invitation_release_before"](origin, source, registered, invitation, raw)
		original = order_git_inputs(root)[0]

		def historical_changed(checkout, lower, upper):
			delta = source["changed"](checkout, lower, upper)
			if checkout == root and (lower, upper) == (signedin_parent, ISOLATED_COPY_BASE) and delta == SIGNEDIN_PATHS:
				return delta - ORDER_COMPOSED.keys()
			if checkout == root and upper == proof["pager"] and delta == PAGER_STYLE:
				return set()
			return delta

		def historical_git(checkout, *args):
			result = source["git"](checkout, *args)
			if (checkout == root and len(args) > 3 and args[:2] == ("ls-tree", "-rz")
					and args[3:] == ("--", *sorted(proof["scope"]))
					and source["ref"](checkout, args[2]) in {proof["release"], proof["main"], proof["head"]}):
				current = dict(ORDER_COMPOSED)
				if b"100644 blob " + INVITE_AFTER.encode() + b"\t" + PAGER_CSS.encode() + b"\0" in result:
					current[PAGER_CSS] = INVITE_AFTER
				for name, oid in current.items():
					row = ("100644 blob " + oid + "\t" + name + "\0").encode()
					frozen = source["git"](checkout, "ls-tree", "-rz", reader["FROZEN"], "--", name)
					if result.count(row) != 1 or not frozen:
						raise ValueError("Invitation release readback contains an unproved source row")
					result = result.replace(row, frozen, 1)
			return result

		return original["invitation_release_before"](origin, dict(source, git=historical_git, changed=historical_changed),
													 registered, invitation, raw)

	return dict(reader, invitation_release_before=release_before, historical_with_invitation=historical), state, metadata, old


@historical_fixture_invocation
def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
	selected = branch == ORDER_BRANCH
	try:
		proof = post_foundry_order_state(root)
		if not proof:
			if selected:
				raise ValueError("Invitation-order governance needs a physical, current-main checkout")
			return _order_previous_stage(root, catalog, schema_errors, task_errors, identity, branch, paths)
		task = json.loads((root / ORDER_TASK).read_bytes())
		schema = json.loads((root / "contracts/engineering/task-contract.schema.json").read_bytes())
		sources = json.loads((root / "docs/source-register.json").read_bytes())
		if (schema_errors(schema, task) or task_errors(task, catalog, sources)
				or not ready(task) or task["task_id"] != "APBRA-85" or task["branch"] != ORDER_BRANCH
				or task["base_commit"] != ORDER_BASE or set(task["allowed_paths"]) != ORDER_PACKET):
			raise ValueError("Issued invitation-order task differs")
		if selected and (identity != "APBRA-85" or paths != ORDER_PACKET or not proof["selected"]):
			raise ValueError("Invitation-order correction requires its exact three paths and physical identity")
		if not selected and paths and paths & {ORDER_TEST, ORDER_TASK}:
			raise ValueError("Invitation-order task and regression require their issuing branch")
		authorities, faults = _order_previous_stage(root, catalog, schema_errors, task_errors, identity,
													 None if selected else branch, None if selected else paths)
		return authorities + ((task, ORDER_PACKET),), faults
	except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
		return (), ["APBRA-85 post-Foundry invitation order denied: " + str(error)]

# APBRA-160 register the native catalogue and download compatibility successor.
DOWNLOAD_MARKER = b"\n# APBRA-160 register the native catalogue and download compatibility successor.\n"
DOWNLOAD_BASE = "2dcf6eaa2bf71cbc83b3fe14239df7c84a1e8e15"
DOWNLOAD_PREVIOUS_BASE = "dd10348028fff27f52f25022583fac17a7393af3"
DOWNLOAD_PREVIOUS_HEAD = "414bd89b9e6e3c2fd4ddd21299b25fb2151c04df"
DOWNLOAD_PREVIOUS_TREE = "43f71f695640423978129efcead998ebde7e8e6a"
DOWNLOAD_PREVIOUS_CHECKER = "1be26d91a32c3f0eeea2dc409f2bff36c7faf7a8801df7a5666576bd6496b924"
DOWNLOAD_CHECKER_SHA = "c8e806fd64e141de4301d63e4e66215f32bffa71f300240fcf239a40710e51e2"
DOWNLOAD_TASK = "tasks/APBRA-160-foundry-v10-native-download-compatibility-20261202.json"
DOWNLOAD_TEST = "tests/bootstrap/test_foundry_v10_native_download_compatibility_scope.py"
DOWNLOAD_PINS = {DOWNLOAD_TASK: "fdd008b57d11a58520df00022947f078fca008be98d2de9b2e0ea921f01ad982", DOWNLOAD_TEST: "f7957d3f2e68d7e94876044675aa123ceb36048982d9579ee9579d8e434efccc"}
DOWNLOAD_PACKET = frozenset(DOWNLOAD_PINS) | {INVITATION_READBACK_WRAPPER}
DOWNLOAD_PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-foundry-v10-native-download-compatibility"
DOWNLOAD_ISSUER = DOWNLOAD_PRODUCT + "-issuance"
DOWNLOAD_PATHS = V10_RESERVED | {
    "apps/api/src/apbra_api/foundry_v10_demo_receiver.py",
    "apps/api/src/apbra_api/request_outputs.py",
    "apps/api/tests/test_native_response_integration.py",
}
_download_previous_prefix = order_prefix
_download_physical_readers = order_git_inputs
_download_previous_sources = _order_previous_sources
_download_previous_stage = stage_authorities
_download_previous_issued = issued_v7_branch


def download_prior_bytes(data):
    if DOWNLOAD_MARKER not in data:
        return None
    compact = data.partition(DOWNLOAD_MARKER)[0]
    begin = b"# Derive the historical public-v2 inverse from the original bootstrap table.\n"
    end = b"# End historical public-v2 inverse.\n"
    if compact.count(begin) != 1 or compact.count(end) != 1:
        raise ValueError("Historical native inverse table is missing or ambiguous")
    before, _, table = compact.partition(begin)
    _, _, after = table.partition(end)
    # The earlier table stored the bootstrap edits a second time as a literal.
    # Reconstruct its exact historical spelling before applying the existing pins.
    prior = before + ("NV_EDITS = " + repr(NV_EDITS) + "\n").encode() + after
    declaration = ('DOWNLOAD_CHECKER_SHA = "' + DOWNLOAD_CHECKER_SHA + '"').encode()
    normalized = declaration.replace(DOWNLOAD_CHECKER_SHA.encode(), b"0" * 64)
    if (data.count(DOWNLOAD_MARKER) != 1 or data.count(declaration) != 1
            or hashlib.sha256(prior).hexdigest() != DOWNLOAD_PREVIOUS_CHECKER
            or hashlib.sha256(data.replace(declaration, normalized, 1)).hexdigest() != DOWNLOAD_CHECKER_SHA):
        raise ValueError("Download compatibility checker or predecessor differs")
    return prior


def download_prefix(root):
    if not safe(root, INVITATION_READBACK_WRAPPER):
        raise ValueError("Missing or unsafe download compatibility checker")
    return download_prior_bytes((root / INVITATION_READBACK_WRAPPER).read_bytes())


def download_historical_reader(original):
    """Pass the authenticated preimage to earlier prefix-specific digest checks."""
    @wraps(original)
    def verify(source):
        previous = download_prior_bytes(source)
        return original(source if previous is None else previous)
    return verify


strip_browser_recovered = download_historical_reader(strip_browser_recovered)
strip_browser_context = download_historical_reader(strip_browser_context)
strip_metadata_recovered = download_historical_reader(strip_metadata_recovered)
strip_invitation_readback_wrapper = download_historical_reader(strip_invitation_readback_wrapper)
strip_report_docs_wrapper = download_historical_reader(strip_report_docs_wrapper)


def order_prefix(root):
    prior = historical_fixture_proof(root, "native-download-prefix", lambda: download_prefix(root))
    if prior is None:
        return _download_previous_prefix(root)
    return prior.partition(ORDER_MARKER)[0]


def download_packet(root):
    for path, checksum in DOWNLOAD_PINS.items():
        if (not safe(root, path) or (root / path).stat().st_mode & 0o111
                or hashlib.sha256((root / path).read_bytes()).hexdigest() != checksum):
            raise ValueError("Missing or changed compatibility registration file: " + path)


def download_earlier_fixture(root):
    """Historical consumers can copy the current checker into a pre-PR210 fixture."""
    if any(os.path.lexists(root / path) for path in DOWNLOAD_PINS):
        return False
    locator = root / ".git"
    if not os.path.lexists(locator):
        return True
    if locator.is_symlink() or not (locator.is_dir() or locator.is_file()):
        raise ValueError("Unusable historical checkout")
    # Resolve exclusively in this physical, full checkout. A missing ref, a
    # shallow boundary or an unrelated Git error cannot establish precedence.
    def query(*args, source=None, check=True):
        return subprocess.run(
            ["git", "--no-replace-objects", "-C", str(root), *args], input=source,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10, check=check,
            env={"PATH": os.defpath, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull},
        )
    if (Path(query("rev-parse", "--show-toplevel").stdout.decode().strip()).resolve() != root.resolve()
            or query("rev-parse", "--is-shallow-repository").stdout != b"false\n"):
        raise ValueError("Historical fixture requires its own full checkout")
    commits = query("rev-list", "--max-count=1", "HEAD").stdout.strip()
    protected = query("rev-parse", "--verify", "refs/remotes/origin/main^{commit}").stdout.strip()
    if not all(re.fullmatch(rb"[0-9a-f]{40}", c) for c in (commits, protected)):
        raise ValueError("Historical fixture refs are unavailable")
    result = query("cat-file", "--batch-check=%(objecttype)", source=(DOWNLOAD_BASE + "\n").encode()).stdout
    if result == (DOWNLOAD_BASE + " missing\n").encode():
        return True
    if result != b"commit\n":
        raise ValueError("Unexpected isolated-copy release object")
    ancestry = [query("merge-base", "--is-ancestor", DOWNLOAD_BASE, c.decode(), check=False).returncode
                for c in (commits, protected)]
    return ancestry == [1, 1]


def download_before_release(root):
    return historical_fixture_proof(root, "native download predecessor fixture",
                                    lambda: download_earlier_fixture(root))


def download_physical_state(root):
    if not os.path.lexists(root / ".git") or download_prefix(root) is None or download_before_release(root):
        return None
    reader, meta = _download_physical_readers(root)
    reader["require_checkout"](root, meta)
    git, ref, delta = meta["git"], meta["ref"], meta["changed"]
    parents, main = reader["parents"], ref(root, meta["MAIN"])
    head = ref(root, "HEAD")
    if (parents(root, git, DOWNLOAD_BASE) != [DOWNLOAD_PREVIOUS_BASE, DOWNLOAD_PREVIOUS_HEAD]
            or ref(root, DOWNLOAD_BASE + "^{tree}") != DOWNLOAD_PREVIOUS_TREE
            or not meta["owner_merge"](root, DOWNLOAD_BASE, ISOLATED_COPY_PRODUCT, ISOLATED_COPY_PRODUCT_PATHS)
            or not meta["ancestor"](root, DOWNLOAD_BASE, main) or not meta["ancestor"](root, main, head)):
        raise ValueError("Native download scope requires the exact ordinary isolated-copy release")
    if git(root, "status", "--porcelain", "--untracked-files=all", "-z"):
        raise ValueError("Native download proof requires a clean working tree")
    download_packet(root)
    raw = lambda checkout, path: (checkout / path).read_bytes()
    for path in DOWNLOAD_PACKET | DOWNLOAD_PATHS:
        if not safe(root, path) or (root / path).stat().st_mode & 0o111:
            raise ValueError("Unsafe compatibility file: " + path)
    if not meta["matches_commit"](root, DOWNLOAD_PACKET | DOWNLOAD_PATHS, head, raw):
        raise ValueError("Native download physical entries differ")

    registered = product = active = None
    previous = DOWNLOAD_BASE
    covered = {}
    overlay = frozenset()
    for revision in git(root, "rev-list", "--first-parent", "--reverse", DOWNLOAD_BASE + ".." + main).decode().split():
        changed = delta(root, previous, revision)
        if changed & (DOWNLOAD_PACKET | DOWNLOAD_PATHS):
            if (changed == DOWNLOAD_PACKET and registered is None and previous == DOWNLOAD_BASE
                    and meta["owner_merge"](root, revision, DOWNLOAD_ISSUER, DOWNLOAD_PACKET)
                    and meta["matches_commit"](root, DOWNLOAD_PACKET, revision, raw)):
                registered = revision
                overlay = frozenset({INVITATION_READBACK_WRAPPER})
            elif (changed == DOWNLOAD_PATHS and registered and product is None
                  and meta["owner_merge"](root, revision, DOWNLOAD_PRODUCT, DOWNLOAD_PATHS)
                  and meta["matches_commit"](root, DOWNLOAD_PATHS, revision, raw)):
                product = revision
                overlay = overlay | DOWNLOAD_PATHS
            else:
                raise ValueError("Native download history contains an unissued or altered transition")
        covered[revision] = overlay
        pair = parents(root, git, revision)
        if len(pair) == 2 and ref(root, revision + "^{tree}") == ref(root, pair[1] + "^{tree}"):
            # Older validators inspect the retained PR child as well as the merge.
            # A complete matching tree carries the very same authenticated preimages.
            if covered.setdefault(pair[1], overlay) != overlay:
                raise ValueError("Conflicting historical views for a released tree")
        previous = revision

    proposed = delta(root, main, head)
    if not registered:
        if (main != DOWNLOAD_BASE or not docs_checkout_candidate(
                root, reader, meta, raw, main, DOWNLOAD_ISSUER, DOWNLOAD_PACKET)):
            raise ValueError("Native download registration must be the selected single child of its actual base")
        active = DOWNLOAD_ISSUER
        overlay = frozenset({INVITATION_READBACK_WRAPPER})
    elif proposed & (DOWNLOAD_PACKET | DOWNLOAD_PATHS):
        if product or not docs_checkout_candidate(root, reader, meta, raw, main, DOWNLOAD_PRODUCT, DOWNLOAD_PATHS):
            raise ValueError("Only the issued five-path native download successor is eligible")
        active = DOWNLOAD_PRODUCT
        overlay = overlay | DOWNLOAD_PATHS
    covered[head] = overlay
    return main, head, registered, product, active, covered


def download_state(root):
    return historical_fixture_proof(root, "native-download-release", lambda: download_physical_state(root))


def download_previous_view(root, reader, meta, original_raw):
    """Expose only the authenticated successor entries as their immutable isolated-copy release entries."""
    proof = download_state(root)
    if proof is None:
        return reader, meta, original_raw
    _, head, _, _, _, covered = proof
    git, ref, changed = meta["git"], meta["ref"], meta["changed"]
    preimages = {p: git(root, "show", DOWNLOAD_BASE + ":" + p) for p in covered[head]}
    physical = {p: (root / p).read_bytes() for p in preimages}

    def overlay(revision):
        return covered.get(revision if re.fullmatch(r"[0-9a-f]{40}", revision) else ref(root, revision), frozenset())

    def raw(origin, path):
        current = original_raw(origin, path)
        return preimages[path] if origin == root and path in preimages and current == physical[path] else current

    def previous_changed(origin, lower, upper):
        actual = changed(origin, lower, upper)
        if origin != root:
            return actual
        left, right = overlay(lower), overlay(upper)
        result = actual - (left | right)
        if left - right:
            result |= changed(origin, DOWNLOAD_BASE, upper) & (left - right)
        if right - left:
            result |= changed(origin, lower, DOWNLOAD_BASE) & (right - left)
        return result

    def matches(origin, paths, revision, contents):
        restored = paths & overlay(revision) if origin == root else set()
        def previous_raw(checkout, path):
            data = contents(checkout, path)
            return preimages[path] if path in preimages and data == physical[path] else data
        return (meta["matches_commit"](origin, restored, DOWNLOAD_BASE, previous_raw)
                and meta["matches_commit"](origin, paths - restored, revision, previous_raw))

    def entries(origin, sources, revision, paths):
        restored = paths & overlay(revision) if origin == root else set()
        if not restored:
            return reader["entries"](origin, sources, revision, paths)
        rows = order_rows(reader, origin, sources, revision, paths - restored)
        rows.update(order_rows(reader, origin, sources, DOWNLOAD_BASE, restored))
        return b"".join(rows[p] + b"\t" + p.encode() + b"\0" for p in sorted(rows))

    return dict(reader, entries=entries), dict(meta, changed=previous_changed, matches_commit=matches), raw


def order_git_inputs(root):
    reader, meta = _download_physical_readers(root)
    reader, meta, _ = download_previous_view(root, reader, meta, lambda origin, path: (origin / path).read_bytes())
    return reader, meta


def _order_previous_sources(root):
    reader, meta, old = _download_previous_sources(root)
    reader, meta, raw = download_previous_view(root, reader, meta, old["raw"])
    reader, meta, raw = parallel_history(root, reader, meta, raw)
    return reader, meta, dict(old, raw=raw)


def issued_v7_branch(branch):
    return branch in {DOWNLOAD_ISSUER, DOWNLOAD_PRODUCT} or _download_previous_issued(branch)


@historical_fixture_invocation
def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    selected = branch in {DOWNLOAD_ISSUER, DOWNLOAD_PRODUCT}
    try:
        if not safe(root, INVITATION_READBACK_WRAPPER) or download_prefix(root) is None:
            if selected or any(os.path.lexists(root / path) for path in DOWNLOAD_PINS):
                raise ValueError("Native download registration has no verified checker")
            return _download_previous_stage(root, catalog, schema_errors, task_errors, identity, branch, paths)
        if download_before_release(root):
            if selected:
                raise ValueError("A historical fixture cannot authorize a native download branch")
            return _download_previous_stage(root, catalog, schema_errors, task_errors, identity, branch, paths)
        download_packet(root)
        task = json.loads((root / DOWNLOAD_TASK).read_bytes())
        schema = json.loads((root / "contracts/engineering/task-contract.schema.json").read_bytes())
        source = json.loads((root / V10_SOURCE).read_bytes())
        if (schema_errors(schema, task) or task_errors(task, catalog, source) or not ready(task)
                or task["task_id"] != REPORT_DOCS_ISSUE or task["base_commit"] != DOWNLOAD_BASE
                or task["branch"] != DOWNLOAD_PRODUCT or frozenset(task["allowed_paths"]) != DOWNLOAD_PATHS
                or len(task["allowed_paths"]) != len(DOWNLOAD_PATHS)):
            raise ValueError("Native download contract differs from the selected task")
        proof = download_state(root)
        if selected and (not proof or proof[4] != branch or identity != REPORT_DOCS_ISSUE
                         or paths != (DOWNLOAD_PACKET if branch == DOWNLOAD_ISSUER else DOWNLOAD_PATHS)):
            raise ValueError("Native download authority requires the exact physical branch and path set")
        authorities, faults = _download_previous_stage(
            root, catalog, schema_errors, task_errors, identity, None if selected else branch, None if selected else paths)
        issuance = dict(task, branch=DOWNLOAD_ISSUER, execution_id=task["execution_id"] + "-ISSUANCE",
                        allowed_paths=sorted(DOWNLOAD_PACKET), restricted_paths=["apps/**", "docs/**", ".github/**",
                               "infra/**", ".env*", "local-data/**"])
        authorities += ((issuance, DOWNLOAD_PACKET),)
        if proof and (proof[3] or proof[4] == DOWNLOAD_PRODUCT):
            authorities += ((dict(task, base_commit=proof[0]), DOWNLOAD_PATHS),)
        return authorities, faults
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        return (), ["APBRA-160 native download compatibility denied: " + str(error)]

# APBRA-160 fixed MVP v4 registration.
MVP_V4_MARKER = b"\n# APBRA-160 fixed MVP v4 registration.\n"
MVP_V4_HASH = "aa24b137fa883111856aaa56cc9eec06b3d9302b2bcc21f07549a21d30debc0f"
MVP_V4_BASE = "3eb2cbbc008b8dafa357fe4bcc43805633623172"
MVP_V4_BRANCH = "agent/APBRA-DEVOPS/APBRA-160-foundry-mvp-v4-registration"
MVP_V4_TASK = "tasks/APBRA-160-foundry-mvp-v4-20261204.json"
MVP_V4_PINS = {
    MVP_V4_TASK: "d63406e8f2900e31c69548e33fca99f8445139d97f90d48687f5a66c375e4257",
    "tests/bootstrap/test_foundry_mvp_v4_registration_scope.py":
        "c5b935cd33eaf81701387e95e73aa03dfe586d1fa5f52eee94f4e3fc3ffbb692",
}
MVP_V4_PATHS = frozenset(MVP_V4_PINS) | {INVITATION_READBACK_WRAPPER}
_mvp_v4_download_prefix = download_prior_bytes
_mvp_v4_readers = _download_physical_readers
_mvp_v4_stage = stage_authorities
_mvp_v4_issued = issued_v7_branch


def mvp_v4_prefix(data):
    prefix, marker, _ = data.partition(MVP_V4_MARKER)
    if marker:
        declaration = f'MVP_V4_HASH = "{MVP_V4_HASH}"'.encode()
        normalized = declaration.replace(MVP_V4_HASH.encode(), b"0" * 64)
        begin = b"# Derive the old bootstrap edit pairs from their indentation and retained lines.\n"
        end = b"# End retained bootstrap edit pairs.\n"
        if (data.count(marker) != 1 or data.count(declaration) != 1
                or prefix.count(begin) != 1 or prefix.count(end) != 1
                or hashlib.sha256(data.replace(declaration, normalized, 1)).hexdigest() != MVP_V4_HASH):
            raise ValueError("MVP v4 checker differs")
        before, _, table = prefix.partition(begin)
        _, _, after = table.partition(end)
        prefix = before + ("BOOT_EDITS = " + repr(BOOT_EDITS) + "\n").encode() + after
    return prefix


def download_prior_bytes(data):
    return _mvp_v4_download_prefix(mvp_v4_prefix(data))


def mvp_v4_packet(root):
    for path in MVP_V4_PATHS:
        source = root / path
        if (not safe(root, path) or source.stat().st_mode & 0o111
                or (path in MVP_V4_PINS and hashlib.sha256(source.read_bytes()).hexdigest() != MVP_V4_PINS[path])):
            raise ValueError("MVP v4 packet differs: " + path)
    wrapper = (root / INVITATION_READBACK_WRAPPER).read_bytes()
    prefix = mvp_v4_prefix(wrapper)
    if prefix == wrapper:
        raise ValueError("MVP v4 checker packet is missing")
    return prefix


def mvp_v4_state(root):
    if (not os.path.lexists(root / ".git")
            or not any(os.path.lexists(root / path) for path in MVP_V4_PINS)):
        return None
    reader, meta = _mvp_v4_readers(root)
    reader["require_checkout"](root, meta)
    git, ref = meta["git"], meta["ref"]
    main, head = ref(root, meta["MAIN"]), ref(root, "HEAD")
    raw = lambda checkout, path: (checkout / path).read_bytes()
    if (not meta["owner_merge"](root, MVP_V4_BASE, DOWNLOAD_PRODUCT, DOWNLOAD_PATHS)
            or not meta["ancestor"](root, MVP_V4_BASE, main)
            or not meta["ancestor"](root, main, head)
            or git(root, "status", "--porcelain", "--untracked-files=all", "-z")):
        raise ValueError("MVP v4 requires a clean protected-base checkout")
    prefix = mvp_v4_packet(root)
    if not meta["matches_commit"](root, MVP_V4_PATHS, head, raw):
        raise ValueError("MVP v4 packet does not match the checked Git entries")
    wrapper = INVITATION_READBACK_WRAPPER
    prior = git(root, "show", MVP_V4_BASE + ":" + wrapper)
    if prefix != prior:
        raise ValueError("MVP v4 predecessor differs")
    if main == MVP_V4_BASE:
        if docs_checkout_candidate(root, reader, meta, raw, main, MVP_V4_BRANCH, MVP_V4_PATHS):
            return prior, frozenset({head}), True
    else:
        release = reader["first_touch"](root, meta, MVP_V4_BASE, main, MVP_V4_PATHS)
        if (release and reader["parents"](root, git, release)[0] == MVP_V4_BASE
                and meta["owner_merge"](root, release, MVP_V4_BRANCH, MVP_V4_PATHS)
                and meta["matches_commit"](root, MVP_V4_PATHS, release, raw)
                and all(not meta["changed"](root, reader["parents"](root, git, c)[0], c) & MVP_V4_PATHS
                        for c in git(root, "rev-list", "--first-parent", release + ".." + main).decode().split())):
            child = reader["parents"](root, git, release)[1]
            descendants = git(root, "rev-list", "--ancestry-path", release + ".." + head).decode().split()
            return prior, frozenset({release, child, *descendants}), False
    raise ValueError("MVP v4 requires its exact registration or ordinary release")


def _download_physical_readers(root):
    reader, meta = _mvp_v4_readers(root)
    state = historical_fixture_proof(root, "mvp-v4-source", lambda: mvp_v4_state(root))
    if state is None:
        return reader, meta
    prior, covered, _ = state
    wrapper = INVITATION_READBACK_WRAPPER
    physical = (root / wrapper).read_bytes()

    def revision(origin, commit):
        return meta["ref"](origin, commit) if origin == root else None

    def changed(origin, lower, upper):
        delta = meta["changed"](origin, lower, upper)
        left, right = revision(origin, lower) in covered, revision(origin, upper) in covered
        if left or right:
            delta.discard(wrapper)
            delta |= meta["changed"](origin, MVP_V4_BASE if left else lower,
                                     MVP_V4_BASE if right else upper) & {wrapper}
        return delta

    def matches(origin, paths, commit, raw):
        if wrapper not in paths or origin != root:
            return meta["matches_commit"](origin, paths, commit, raw)
        target = MVP_V4_BASE if revision(origin, commit) in covered else commit
        value = raw(root, wrapper)
        return (meta["matches_commit"](root, {wrapper}, target,
                                       lambda _, path: prior if value == physical else value)
                and meta["matches_commit"](root, paths - {wrapper}, commit, raw))

    return reader, dict(meta, changed=changed, matches_commit=matches)


def issued_v7_branch(branch):
    return branch == MVP_V4_BRANCH or _mvp_v4_issued(branch)


@historical_fixture_invocation
def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    selected = branch == MVP_V4_BRANCH
    try:
        proof = historical_fixture_proof(root, "mvp-v4-source", lambda: mvp_v4_state(root))
        if selected and (not proof or not proof[2] or identity != REPORT_DOCS_ISSUE or paths != MVP_V4_PATHS):
            raise ValueError("MVP v4 requires the exact registration scope")
        authorities, faults = _mvp_v4_stage(root, catalog, schema_errors, task_errors, identity,
                                            None if selected else branch, None if selected else paths)
        # A Git-less bootstrap snapshot can inventory the pinned packet only.
        # The earlier selected-branch check still demands physical Git proof.
        snapshot = not os.path.lexists(root / ".git") and any(
            os.path.lexists(root / path) for path in MVP_V4_PINS)
        if snapshot:
            mvp_v4_packet(root)
        if proof or snapshot:
            task, schema, source = (json.loads((root / path).read_bytes()) for path in (
                MVP_V4_TASK, "contracts/engineering/task-contract.schema.json", V10_SOURCE))
            if schema_errors(schema, task) or task_errors(task, catalog, source) or not ready(task):
                raise ValueError("Invalid MVP v4 registration task")
            authorities += ((task, MVP_V4_PATHS),)
        return authorities, faults
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        return (), ["APBRA-160 MVP v4 registration denied: " + str(error)]

# APBRA-85 parallel governance release.
PARALLEL_MARKER = b"\n# APBRA-85 parallel governance release.\n"
PARALLEL_SHA = "bb371d6e5b5346b4b12de70d51fa00ede3ec176295678bc9d9152f6a1e368859"
PARALLEL_BASE = "8208ba023c5bb670984d75ff77f5495f2f12dc9a"
PARALLEL_BRANCH = "agent/APBRA-DEVOPS/APBRA-85-parallel-governance-ci"
PARALLEL_TASK = "tasks/APBRA-85-parallel-governance-ci-20261204.json"
PARALLEL_PINS = {
    PARALLEL_TASK: "7f70683dd67dfc9b661e4e7681cc15c48680c137df2d48fad44d405aba2cf42f",
    V3_PATH: "d14d9871b973673a649ca0ec8122b78ea712d20488746a443b5f934bc03221f5",
    "scripts/bootstrap_governance_shard.py": "293be140484de9e48f01b6fa6bac517dc21acc9caa3c6725293c0c321dcfd863",
    "tests/bootstrap/test_ci_browser_registration_v3_scope.py": "cbd8b1548dafc7e05536cd808f7f4ed462d538bb18b7911a17e71fa41a00290e",
    "tests/bootstrap/test_workflow_secrets.py":
        "2e3735947ac4bb5de32ee1bac0fcda47442ce822463bbcbb0c471b3fd13f7023",
    "tests/bootstrap/test_recovered_native_registration_scope.py": "f82f0c0f74c16b9a330fd362c13d9dd61c8b66a87a89e3b2019e628ca866e34e",
    ".github/workflows/bootstrap.yml": "2d67bfa7e4b78a736707954bc6c1de7d1fb16f902b1e2c88f2b43b3f5a826c49",
}
PARALLEL_PATHS = PARALLEL_PINS.keys() | {INVITATION_READBACK_WRAPPER}
_parallel_readers = _mvp_v4_readers
_parallel_prefix = mvp_v4_prefix
_parallel_stage = stage_authorities
_parallel_branch = issued_v7_branch
_parallel_v3 = v3_safe


def parallel_previous(data):
    previous, marker, _ = data.partition(PARALLEL_MARKER)
    if not marker:
        return data
    declaration = f'PARALLEL_SHA = "{PARALLEL_SHA}"'.encode()
    normalized = b'PARALLEL_SHA = "' + b"0" * 64 + b'"'
    previous = previous.replace(b"parallel_test_bytes(root, path)", b"(root / path).read_bytes()", 1)
    previous = previous.replace(b"    reader, meta, raw = parallel_history(root, reader, meta, raw)\n", b"", 1)
    lead, start, block = previous.partition(b"\n# APBRA-85 preserve the frozen invitation")
    historical, end, tail = block.partition(b"\n# APBRA-160 register the native catalogue")
    historical = re.sub(rb"^\t+", lambda match: b" " * (4 * len(match[0])), historical, flags=re.M)
    previous = lead + start + historical + end + tail
    if (data.count(marker) != 1 or data.count(declaration) != 1
            or hashlib.sha256(data.replace(declaration, normalized, 1)).hexdigest() != PARALLEL_SHA
            or hashlib.sha256(previous).hexdigest() != "d82fb3dfae2c870c8e8f86892917aed0d23c83ee4e73692fccfa47c495b8b7a7"):
        raise ValueError("Parallel checker or its predecessor differs")
    return previous


def mvp_v4_prefix(data):
    return _parallel_prefix(parallel_previous(data))


def v3_safe(root):
    return _parallel_v3(root) or (safe(root, V3_PATH)
                                 and hashlib.sha256((root / V3_PATH).read_bytes()).hexdigest() == PARALLEL_PINS[V3_PATH])


def parallel_packet(root):
    for path in PARALLEL_PATHS:
        if (not safe(root, path) or (root / path).stat().st_mode & 0o111
                or (path in PARALLEL_PINS and hashlib.sha256((root / path).read_bytes()).hexdigest() != PARALLEL_PINS[path])):
            raise ValueError("Parallel governance packet differs: " + path)
    checker = (root / INVITATION_READBACK_WRAPPER).read_bytes()
    if parallel_previous(checker) == checker:
        raise ValueError("Parallel governance checker missing")
    return json.loads((root / PARALLEL_TASK).read_bytes())


def parallel_state(root):
    if not any(os.path.lexists(root / name) for name in (PARALLEL_TASK, "scripts/bootstrap_governance_shard.py")):
        return None

    def verify():
        if not os.path.lexists(root / ".git"):
            return None
        parallel_packet(root)
        reader, meta = _parallel_readers(root)
        return V3["parallel_policy"]()["physical_scope"](
            root, reader, meta, PARALLEL_BASE, PARALLEL_BRANCH, PARALLEL_PATHS)

    return historical_fixture_proof(root, "parallel-governance", verify)


def parallel_history(root, reader, meta, raw):
    state = parallel_state(root)
    if not state:
        return reader, meta, raw
    old_paths = PARALLEL_PATHS - {PARALLEL_TASK, "scripts/bootstrap_governance_shard.py"}
    return V3["parallel_policy"]()["historical_view"](root, reader, meta, state[0], PARALLEL_BASE, old_paths, raw)


def parallel_test_bytes(root, path):
    data = (root / path).read_bytes()
    if path in PARALLEL_PINS and hashlib.sha256(data).hexdigest() == PARALLEL_PINS[path]:
        return V3["parallel_policy"]()["previous_v3_test"](Path(path).name, data)
    return data


def _mvp_v4_readers(root):
    reader, meta = _parallel_readers(root)
    reader, meta, _ = parallel_history(root, reader, meta, lambda directory, path: (directory / path).read_bytes())
    return reader, meta


def issued_v7_branch(branch):
    return branch == PARALLEL_BRANCH or _parallel_branch(branch)


@historical_fixture_invocation
def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    selected = branch == PARALLEL_BRANCH
    try:
        state = parallel_state(root)
        if selected and (not state or not state[1] or identity != "APBRA-85" or paths != PARALLEL_PATHS):
            raise ValueError("Parallel governance requires its exact issued checkout")
        tasks, faults = _parallel_stage(root, catalog, schema_errors, task_errors, identity,
                                       None if selected else branch, None if selected else paths)
        if state:
            task = parallel_packet(root)
            schema = json.loads((root / "contracts/engineering/task-contract.schema.json").read_bytes())
            sources = json.loads((root / "docs/source-register.json").read_bytes())
            if schema_errors(schema, task) or task_errors(task, catalog, sources) or not ready(task):
                raise ValueError("Invalid parallel governance contract")
            tasks += ((task, frozenset(PARALLEL_PATHS)),)
        return tasks, faults
    except (KeyError, OSError, ValueError, TypeError, subprocess.SubprocessError) as error:
        return (), ["Parallel governance denied: " + str(error)]
