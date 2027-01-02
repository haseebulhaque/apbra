import {Pagination,usePagedItems,type PageSize} from './AdminUI';
import React,{useCallback,useEffect,useRef,useState} from 'react';
import {tenantReportApi, type TenantConversation, type ReportTurn,ApiError,verifiedReportDownload,validRequestOutputPage,acceptanceApi,conversationApi,nativeFilesApi,requestOutputsApi,savedAzureApi,type AcceptanceState,type CaseRecord,type DurableQuestion,type DemoPurpose,type NativeReceipt,type NativeAnswer,type NativeAnalysisPreview,type RequestOutput,type RequestOutputPage} from './api';
import {DurableConversation} from './durableConversation';
import {agentAvailabilityMessage,BusinessJourneyError,requireCurrent,runBusinessAgent,nativeAnalysisPreview,discussionReply,answerDraft,canReviewNativeGoal} from './businessAgent';

type Step='goal'|'information'|'understanding'|'confirm'|'generate'|'report';
const steps:Array<[Step,string]>=[['goal','Goal'],['information','Supporting information'],['understanding','Understanding'],['confirm','Confirm'],['generate','Generate'],['report','Download']];
const empty:AcceptanceState={interpretation:null,confirmed_contract:null};
export const currentAIUnderstanding=(state:AcceptanceState,version:number)=>Boolean(state.interpretation?.current&&state.interpretation.context_version===version&&state.interpretation.simulation==='QUALIFIED_SERVER_MODEL');
export const canConfirmAIUnderstanding=(state:AcceptanceState,version:number,reviewed:boolean,unsaved:boolean)=>currentAIUnderstanding(state,version)&&state.interpretation?.state==='READY_FOR_CONFIRMATION'&&state.interpretation.questions.every(question=>!question.required)&&reviewed&&!unsaved;
export function v10ReportSource(provenance:unknown):string|null{
 if(provenance==='OFFLINE_FIXTURE')return 'Synthetic report package from an offline test fixture.';
 if(provenance==='LIVE_METADATA_VERIFIED')return 'Verified service records identify Microsoft Foundry and its file tool as the source of this package.';
 return null;
}
export function isCurrentV10Report(file:RequestOutput,record:CaseRecord,receiptId?:string){
 return file.case_id===record.id&&file.request_version_id===record.current_request_version_id
  &&file.context_version===record.semantic_context_version&&file.native_task==='FULL_REPORT_ARTIFACT'
  &&v10ReportSource(file.v10_provenance)!==null
  &&file.origin==='NATIVE_OUTPUT'&&file.delivery_kind==='V10_REPORT_ORIGINAL'&&file.content_verification==='PACKAGE_CHECKED'
  &&typeof file.id==='string'&&file.id.length>0&&typeof file.filename==='string'&&file.filename.length>0
  &&typeof file.native_receipt_id==='string'&&file.native_receipt_id.length>0
  &&(receiptId===undefined||file.native_receipt_id===receiptId)
  &&Number.isSafeInteger(file.bytes)&&file.bytes>0&&/^[a-f0-9]{64}$/.test(file.sha256);
}
export function reportWorkspaceKey(record:CaseRecord,csrfToken:string,role:string){
 return JSON.stringify([record.company_id,record.id,csrfToken,role]);
}

export function BusinessReportJourney(props:React.ComponentProps<typeof ReportJourney>){
 return <ReportJourney key={reportWorkspaceKey(props.record,props.csrfToken,props.actorRole)} {...props}/>;
}

export function reportRoute(files:RequestOutputPage,record:CaseRecord){
 if(!validRequestOutputPage(files,record.id,record.semantic_context_version,record.company_id)
    ||(files.tenant_reports!==undefined&&typeof files.tenant_reports!=='boolean')
    ||(files.tenant_reports&&files.demo_mode))throw new BusinessJourneyError('Saved file context changed. Reopen this report.');
 return {demo:files.demo_mode==='FOUNDRY_V10',tenant:files.tenant_reports===true};
}

function ReportJourney({record,csrfToken,actorRole,goal,initialInformation=false,visible=true,unsavedGoal=false,onContextChanged,onReportReady,onError}:{record:CaseRecord;csrfToken:string;actorRole:string;goal:React.ReactNode;initialInformation?:boolean;visible?:boolean;unsavedGoal?:boolean;onContextChanged:(version:number)=>void;onReportReady:(ready:boolean)=>void;onError:(error:unknown)=>void}){
 const [informationPending,setInformationPending]=useState(false);
 const informationPendingChange=useCallback((value:boolean)=>setInformationPending(value),[]);
 const [step,setStep]=useState<Step>(initialInformation?'information':'goal'),[state,setState]=useState<AcceptanceState>(empty),[loaded,setLoaded]=useState(false),[analysisSaved,setAnalysisSaved]=useState(false),[busy,setBusy]=useState(false),[status,setStatus]=useState(''),[error,setError]=useState(''),[recheck,setRecheck]=useState(false),[reviewed,setReviewed]=useState(false),[answers,setAnswers]=useState<Record<string,string>>({}),[refinement,setRefinement]=useState(''),[original,setOriginal]=useState<NativeAnswer|null>(null),[outputs,setOutputs]=useState<RequestOutput[]>([]),[reportReceipts,setReportReceipts]=useState<string[]>([]),[filePage,setFilePage]=useState<RequestOutputPage|null>(null),[reportAvailable,setReportAvailable]=useState(false);
 const [preview,setPreview]=useState<NativeAnalysisPreview|null>(null);
 const [routeAttempt,retryRoute]=useState(0);
 const [route,setRoute]=useState<{binding:string;demo:boolean;tenant:boolean}|null>(null);
 const [reportStarted,setReportStarted]=useState(false);
 const [downloaded,setDownloaded]=useState('');
 const binding=JSON.stringify([record.current_request_version_id,record.semantic_context_version,routeAttempt]),active=useRef(binding),mounted=useRef(false),flight=useRef(false),auto=useRef(''),pending=useRef<{signature:string;key:string}|null>(null),heading=useRef<HTMLHeadingElement>(null);
 const focusScope=[record.company_id,record.id,csrfToken,actorRole].join(':'),returnFocus=useRef<string|null>(null);
 active.current=binding;
 const admin=['COMPANY_OWNER','COMPANY_ADMIN'].includes(actorRole);
 const routeKnown=route?.binding===binding;
 const demo=routeKnown&&route.demo;
 const current=()=>mounted.current&&active.current===binding;
 function failure(value:unknown){if(!current())return;setStatus('');setRecheck(value instanceof BusinessJourneyError&&value.safeToRecheck);setError(value instanceof BusinessJourneyError?value.message:'This action could not be completed. Your saved work is safe. Ask your administrator to review the failure before trying again.');if(value instanceof ApiError&&[401,403,404].includes(value.status))onError(value);if(value instanceof BusinessJourneyError&&value.accessError)onError(value.accessError);}
 useEffect(()=>{mounted.current=true;return()=>{mounted.current=false}},[]);
 useEffect(()=>{let alive=true;setLoaded(false);setAnalysisSaved(false);setReportStarted(false);setDownloaded('');setState(empty);setReviewed(false);setAnswers({});setOriginal(null);setPreview(null);setOutputs([]);setReportReceipts([]);setFilePage(null);setReportAvailable(false);setError('');setStatus('');onReportReady(false);
  void Promise.all([acceptanceApi.state(record.id),requestOutputsApi.page(record.id),admin?savedAzureApi.list(record.id):Promise.resolve({items:[]})]).then(async([acceptance,files,receipts])=>{
   if(!alive||!current())return;
   setRoute({binding,...reportRoute(files,record)});
   if(files.tenant_reports){setLoaded(true);return;}
   setReportStarted(receipts.items.some(item=>item.task==='FULL_REPORT_ARTIFACT'));
   let accepted=acceptance;
   // File history is independently retained; failed analysis recovery must not
   // hide already authorized downloads.
   setState(acceptance);setOutputs(files.items);setFilePage(files);setReportAvailable(files.current_context_version===record.semantic_context_version&&files.current_report_available);
   setReportReceipts(receipts.items.filter(item=>item.task==='REPORT_DESIGN'&&item.state==='RECEIVED'&&item.provider_status==='completed'&&item.context_version===record.semantic_context_version&&item.receipt_id).map(item=>item.receipt_id!));
   const prior=receipts.items.find(item=>item.task==='REQUIREMENT_ANALYSIS'&&item.context_version===record.semantic_context_version);
   setAnalysisSaved(!!prior);
   if(prior?.receipt_id){
    const saved=await savedAzureApi.view(record.id,prior.receipt_id);if(!alive||!current())return;
    if(saved.receipt_id!==prior.receipt_id||saved.context_version!==record.semantic_context_version)throw new BusinessJourneyError('The saved AI answer does not match this request.');
    setOriginal(saved);
    // Recover interrupted local admission from retained bytes; never send AI
    // again and never confirm requirements on the user's behalf.
    if(!currentAIUnderstanding(accepted,record.semantic_context_version)&&prior.state==='RECEIVED'&&prior.provider_status==='completed'){
     const check=await savedAzureApi.contract(record.id,prior.receipt_id);if(!alive||!current())return;
     if(check.recognized&&check.current&&check.task==='REQUIREMENT_ANALYSIS'&&check.context_version===record.semantic_context_version){
      if(check.analysis_preview){
       setPreview(nativeAnalysisPreview(check,prior.receipt_id,record.semantic_context_version));
      }else{
      const intake=await savedAzureApi.intake(record.id,prior.receipt_id,record.semantic_context_version,check.settings_id,csrfToken);if(!alive||!current())return;
      if(!intake.accepted)throw new BusinessJourneyError('Your saved AI answer could not be prepared for review. Nothing was confirmed or sent again.');
      accepted=await acceptanceApi.state(record.id);if(!alive||!current())return;
      }
     }
    }
   }else if(prior){setError('An earlier AI request needs an administrator to check its status. It has not been retried.')}
   setState(accepted);setOutputs(files.items);setFilePage(files);setReportAvailable(files.current_context_version===record.semantic_context_version&&files.current_report_available);
   setReportReceipts(receipts.items.filter(item=>item.task==='REPORT_DESIGN'&&item.state==='RECEIVED'&&item.provider_status==='completed'&&item.context_version===record.semantic_context_version&&item.receipt_id).map(item=>item.receipt_id!));setLoaded(true);
  }).catch(value=>{if(alive&&current()){setLoaded(true);failure(value)}});
  return()=>{alive=false};
 },[binding]);
 const interpretation=currentAIUnderstanding(state,record.semantic_context_version)?state.interpretation:null;
 const previewReady=canReviewNativeGoal(preview,record.semantic_context_version,admin);
 const confirmed=Boolean(interpretation&&state.confirmed_contract?.current&&state.confirmed_contract.interpretation_id===interpretation?.id);
 const acknowledgedPage=usePagedItems(outputs,binding);
 const displayedOutputs=filePage?outputs:acknowledgedPage.items;
 const readyOutputs=outputs.filter(item=>demo?isCurrentV10Report(item,record):item.context_version===record.semantic_context_version&&item.delivery_kind==='GENERATED_FILE'&&(item.native_task==='REPORT_DESIGN'||!!item.native_receipt_id&&reportReceipts.includes(item.native_receipt_id)));
 const displayedReadyOutputs=displayedOutputs.filter(item=>readyOutputs.some(ready=>ready.id===item.id));
 const otherFiles=displayedOutputs.filter(file=>!readyOutputs.some(ready=>ready.id===file.id));
 const hasReport=readyOutputs.length>0||reportAvailable&&(!demo||(filePage?.pages??0)>1);
 useEffect(()=>{onReportReady(hasReport)},[hasReport]);
 useEffect(()=>{if(visible&&routeKnown)heading.current?.focus()},[step,visible,routeKnown]);
 useEffect(()=>{
  if(returnFocus.current!==null&&returnFocus.current!==focusScope)returnFocus.current=null;
  if(returnFocus.current&&!busy&&loaded&&!flight.current){returnFocus.current=null;if(visible&&document.activeElement===document.body)heading.current?.focus()}
 });
 async function operate(action:()=>Promise<void>){if(flight.current)return;returnFocus.current=focusScope;flight.current=true;setBusy(true);setError('');setRecheck(false);try{await action()}catch(value){failure(value)}finally{flight.current=false;if(mounted.current)setBusy(false);if(current())setStatus('')}}
 async function sendDemoAction(task:DemoPurpose,contractId?:string):Promise<NativeReceipt>{
  const version=record.semantic_context_version;
  const input=await savedAzureApi.input(record.id,task,contractId);requireCurrent(current);
  if(input.demo_mode!=='FOUNDRY_V10'||input.context_version!==version||input.request_version_id!==record.current_request_version_id){
   throw new BusinessJourneyError('This report or its connection has changed. Reopen the current report before continuing.');
  }
  const unavailable=agentAvailabilityMessage(input);
  if(unavailable)throw new BusinessJourneyError(unavailable);
  setStatus(task==='REQUIREMENT_ANALYSIS'?'Reviewing the saved goal and its source file…':'Generating the Power BI project from your confirmed requirements…');
  if(task==='REQUIREMENT_ANALYSIS')setAnalysisSaved(true);else setReportStarted(true);
  let receipt:NativeReceipt;
  try{
   const response=await savedAzureApi.receive(record.id,version,input.settings_id,crypto.randomUUID(),csrfToken,{
    task,explicit_demo_action:true,...(contractId?{confirmed_contract_id:contractId}:{}),
   });
   receipt=response.native_response;
  }catch(cause){
   throw new BusinessJourneyError('The outcome of this request could not be confirmed. Reopen the report to check its saved history. No retry was sent.',false,cause instanceof ApiError&&[401,403,404].includes(cause.status)?cause:undefined);
  }
  requireCurrent(current);
  if(receipt.task!==task||receipt.context_version!==version||receipt.state!=='RECEIVED'||receipt.http_status!==200||receipt.provider_status!=='completed'||!receipt.receipt_id){
   throw new BusinessJourneyError('The requested step did not return a completed result for this report. Its recorded attempt can be inspected in the report history.');
  }
  return receipt;
 }
 async function analyze(){
  if(!admin){setError('This AI workflow currently requires an authorized company administrator. Your requirements and files remain saved.');return;}
  await operate(async()=>{
   if(!routeKnown||demo&&analysisSaved)return;
   let answer:NativeAnswer;
   if(demo){
    const receipt=await sendDemoAction('REQUIREMENT_ANALYSIS');
    answer=await savedAzureApi.view(record.id,receipt.receipt_id!);requireCurrent(current);
    if(answer.receipt_id!==receipt.receipt_id||answer.context_version!==record.semantic_context_version)throw new BusinessJourneyError('The saved analysis does not match the current request.');
   }else{
    const result=await runBusinessAgent({caseId:record.id,contextVersion:record.semantic_context_version,csrfToken,task:'REQUIREMENT_ANALYSIS',current,storage:sessionStorage,progress:setStatus});
    answer=result.answer;
   }
   setOriginal(answer);
   const check=await savedAzureApi.contract(record.id,answer.receipt_id);requireCurrent(current);
   if(!check.recognized||!check.current||check.task!=='REQUIREMENT_ANALYSIS'||check.receipt_id!==answer.receipt_id||check.context_version!==record.semantic_context_version)throw new BusinessJourneyError('AI returned an answer, shown below, but it could not be prepared for confirmation. It has been saved unchanged. Your administrator needs to resolve this response format; nothing was confirmed.');
   if(check.analysis_preview){
    setPreview(nativeAnalysisPreview(check,answer.receipt_id,record.semantic_context_version));setReviewed(false);return;
   }
   const intake=await savedAzureApi.intake(record.id,answer.receipt_id,record.semantic_context_version,check.settings_id,csrfToken);requireCurrent(current);
   if(!intake.accepted)throw new BusinessJourneyError('The AI answer remains saved, but it could not be used as the current understanding. Nothing was confirmed.');
   const next=await acceptanceApi.state(record.id);requireCurrent(current);
   if(!currentAIUnderstanding(next,record.semantic_context_version))throw new BusinessJourneyError('The AI understanding could not be verified for this request. Nothing was confirmed.');
   setState(next);setReviewed(false);
  });
 }
 useEffect(()=>{if(!routeKnown||route?.tenant||demo||!visible||step!=='understanding'||!loaded||unsavedGoal||interpretation||preview||analysisSaved||busy||flight.current||auto.current===binding)return;auto.current=binding;void analyze()},[visible,step,loaded,binding,unsavedGoal,busy,analysisSaved,routeKnown,demo]);
 async function addAnswer(question?:DurableQuestion,suggestion?:{id:string;label:string}){
  const text=(suggestion?.label??(question?answerDraft(answers,question.id):refinement)).trim();if(!text||unsavedGoal)return;
  const authoritative=Boolean(question&&interpretation);
  const message=discussionReply(question,text);
  const payload=question&&interpretation?{questionId:question.id,interpretationId:interpretation.id,rawAnswer:text,suggestionId:suggestion?.id??'',decision:suggestion?'ACCEPT':'FREE_TEXT'}:{text:message};
  const signature=JSON.stringify([binding,payload]);if(pending.current?.signature!==signature)pending.current={signature,key:crypto.randomUUID()};
  await operate(async()=>{setStatus('Saving your answer…');const event=await conversationApi.append(record.id,authoritative?'RAW_ANSWER':'USER_MESSAGE',payload,record.semantic_context_version,pending.current!.key,csrfToken);requireCurrent(current);
   if(!event.semantic_context_version||event.semantic_context_version<=record.semantic_context_version)throw new BusinessJourneyError('The updated request could not be verified. Reload your saved report before continuing.');
   pending.current=null;setAnswers({});setRefinement('');setReviewed(false);setStep('understanding');onContextChanged(event.semantic_context_version);
  });
 }
 async function continueToConfirmation(){
  if(busy||unsavedGoal||!reviewed||Object.values(answers).some(value=>value.trim())||refinement.trim())return;
  if(interpretation){if(canConfirmAIUnderstanding(state,record.semantic_context_version,reviewed,unsavedGoal))setStep('confirm');return;}
  if(!previewReady||!preview)return;
  await operate(async()=>{
   setStatus('Preparing your reviewed AI understanding…');
   const check=await savedAzureApi.contract(record.id,preview.receipt_id);requireCurrent(current);
   const fresh=nativeAnalysisPreview(check,preview.receipt_id,record.semantic_context_version);
   if(!fresh||JSON.stringify(fresh)!==JSON.stringify(preview))throw new BusinessJourneyError('The AI understanding changed. Review the current answer before confirming.');
   const intake=await savedAzureApi.intake(record.id,preview.receipt_id,record.semantic_context_version,check.settings_id,csrfToken);requireCurrent(current);
   if(!intake.accepted||!intake.interpretation)throw new BusinessJourneyError('Your AI understanding could not be prepared for confirmation. Nothing was confirmed.');
   const next=await acceptanceApi.state(record.id);requireCurrent(current);
   if(!currentAIUnderstanding(next,record.semantic_context_version)||next.interpretation?.id!==intake.interpretation.id||!canConfirmAIUnderstanding(next,record.semantic_context_version,true,false))throw new BusinessJourneyError('The current AI understanding could not be verified. Nothing was confirmed.');
   setState(next);setPreview(null);setStep('confirm');
  });
 }
 async function confirm(){if(!interpretation||!canConfirmAIUnderstanding(state,record.semantic_context_version,reviewed,unsavedGoal)||Object.values(answers).some(value=>value.trim())||refinement.trim())return;
  await operate(async()=>{setStatus('Saving your confirmation…');const contract=await acceptanceApi.confirm(record.id,interpretation.id,record.semantic_context_version,csrfToken);requireCurrent(current);setState(previous=>({...previous,confirmed_contract:contract}));setStep('generate')});
 }
 async function outputPage(number:number,size:PageSize,snapshot?:string){
  await operate(async()=>{setStatus('Loading saved files…');const page=await requestOutputsApi.page(record.id,number,size,snapshot);requireCurrent(current);
   if(!validRequestOutputPage(page,record.id,record.semantic_context_version,record.company_id))throw new BusinessJourneyError('Saved file context changed. Reopen this report.');
   setOutputs(page.items);setFilePage(page);setReportAvailable(page.current_report_available);
  });
 }
 async function generate(){if(!confirmed||unsavedGoal||!state.confirmed_contract)return;
  if(!routeKnown)return;
  if(demo){
   if(reportStarted||hasReport)return;
   await operate(async()=>{
    const receipt=await sendDemoAction('FULL_REPORT_ARTIFACT',state.confirmed_contract!.id);
    const file=receipt.report_output;
    if(!file||!isCurrentV10Report(file,record,receipt.receipt_id!)){
     throw new BusinessJourneyError('The response was recorded. It did not deliver a verified report package for these requirements. Check other saved files in Download.');
    }
    setFilePage(null);setOutputs([file]);setReportAvailable(true);setStep('report');
   });
   return;
  }
  await operate(async()=>{const result=await runBusinessAgent({caseId:record.id,contextVersion:record.semantic_context_version,csrfToken,task:'REPORT_DESIGN',contractId:state.confirmed_contract!.id,current,storage:sessionStorage,progress:setStatus});setOriginal(result.answer);setReportReceipts(previous=>[...previous,result.answer.receipt_id]);
   const files=await nativeFilesApi.list(record.id,result.answer.receipt_id);requireCurrent(current);
   if(!files.retrieval_configured||!files.items.some(file=>file.savable))throw new BusinessJourneyError('AI returned an answer, but no downloadable report file is available. The answer is saved unchanged. Your administrator can review the delivery problem.');
   setStatus('Saving the files returned by AI…');
   const acknowledged:RequestOutput[]=[];
   for(const file of files.items.filter(file=>file.savable)){requireCurrent(current);const saved=await nativeFilesApi.save(record.id,result.answer.receipt_id,file.index,record.semantic_context_version,crypto.randomUUID(),csrfToken);requireCurrent(current);acknowledged.push(saved.output);setFilePage(null);setOutputs([...acknowledged]);setReportAvailable(true);}
   requireCurrent(current);setStep('report');
   try{const page=await requestOutputsApi.page(record.id);requireCurrent(current);if(!validRequestOutputPage(page,record.id,record.semantic_context_version,record.company_id))throw new BusinessJourneyError('Saved file context changed.');setOutputs(page.items);setFilePage(page);setReportAvailable(page.current_report_available)}catch{requireCurrent(current);setError('Files were saved. The list could not refresh; reopen this report to reload its full history.')}
   if(files.items.some(file=>!file.savable))setError('Some files returned by AI could not be delivered. Available files are shown; your administrator can review the remaining delivery problem.');
  });
 }
 async function downloadReport(file:RequestOutput){
  await operate(async()=>{
   setStatus('Checking your download against the original file…');
   let blob:Blob;
   try{blob=await verifiedReportDownload(record.id,file)}
   catch(cause){
    if(cause instanceof ApiError&&cause.code==='REPORT_DIGEST_MISMATCH')throw new BusinessJourneyError('The download did not match the original file. Reopen the report before downloading again.');
    throw cause;
   }
   requireCurrent(current);
   const url=URL.createObjectURL(blob);
   try{
    const link=document.createElement('a');link.href=url;link.download=file.filename;
    document.body.append(link);link.click();link.remove();
   }finally{window.setTimeout(()=>URL.revokeObjectURL(url),1000)}
   setDownloaded(file.sha256);
  });
 }
 // A save changes context, but the queue still belongs to this request.
 // Keep the panel mounted and hide its controls until the new route is known.
 const loading=!routeKnown&&(loaded&&error
   ? <p role="alert">We couldn’t open this report. <button type="button" onClick={()=>retryRoute(n=>n+1)}>Retry loading report</button></p>
   : <p role="status">Loading your report…</p>);
 if(route?.tenant)return <>{loading}<div hidden={!routeKnown}>
   <TenantReportFlow {...{record,csrfToken,actorRole,goal,initialInformation,unsavedGoal,onContextChanged,onReportReady,onError}} visible={visible&&routeKnown}/>
 </div></>;
 const index=steps.findIndex(([key])=>key===step);
 const display=interpretation??(admin&&preview?.context_version===record.semantic_context_version?preview:null);
 const summary=display?.confirmation_summary;
 return <>{loading}<section hidden={!routeKnown} className="report-wizard business-report-journey" aria-label="Create your report" aria-busy={busy}>
  <nav aria-label="Report steps"><ol className="journey-steps">{steps.map(([key,label],i)=><li key={key} className={key===step?'active':'available'}><button type="button" disabled={busy||informationPending&&key!=='information'||key==='confirm'&&!confirmed&&!canConfirmAIUnderstanding(state,record.semantic_context_version,reviewed,unsavedGoal)||key==='generate'&&!confirmed} aria-current={key===step?'step':undefined} onClick={()=>setStep(key)}><span className="step-number" aria-hidden="true">{i+1}</span><strong>{label}</strong></button></li>)}</ol></nav>
  <div className="wizard-step-heading"><span className="eyebrow">Step {index+1} of {steps.length}</span><h2 ref={heading} tabIndex={-1}>{steps[index][1]}</h2></div>
  {unsavedGoal&&<p role="status" className="state-callout warning">Save your goal changes before AI reviews this request or you confirm it.</p>}
  {busy&&<div role="status" aria-live="polite" className="state-callout info"><span className="processing-spinner" aria-hidden="true"/>{status||'Working…'}</div>}
  {error&&<p role="alert" className="state-callout danger">{error}</p>}{error&&recheck&&!demo&&step==='understanding'&&<button disabled={busy||unsavedGoal||!admin} onClick={()=>void analyze()}>Continue AI review when available</button>}
  <div hidden={step!=='goal'}>{goal}</div>
  <div hidden={step!=='information'}>{route&&<DurableConversation record={record} csrfToken={csrfToken} actorRole={actorRole} visibleStep="information" businessInformationOnly onInformationPendingChange={informationPendingChange} onContextChanged={onContextChanged} onError={onError}/>}</div>
  {['understanding','confirm'].includes(step)&&<section aria-label="AI understanding">
   {!loaded&&<p role="status">Loading your saved requirements…</p>}
   {summary?<><h3>Here’s what AI understands</h3><p>{summary.objective}</p><div className="understanding-grid">{[{label:'Business questions',items:summary.businessQuestions},{label:'Measures',items:summary.kpiDefinitions},{label:'Scope and timing',items:summary.scopeAndTime},{label:'Ways to explore',items:summary.dimensionsAndFilters},{label:'Business definitions',items:summary.lifecycleDefinitions},{label:'Policy decisions',items:summary.materialPolicyDecisions}].filter(group=>group.items.length).map(group=><div key={group.label}><h4>{group.label}</h4><ul>{group.items.map((text,i)=><li key={i}>{text}</li>)}</ul></div>)}</div>
   {display&&['requestedScope','deliverableScope','suggestedAlternatives','assumptions','limitations','omittedScope','unsupportedScope'].map(key=>Array.isArray(display.interpretation[key])&&<section key={key}><h4>{({requestedScope:'Requested scope',deliverableScope:'What AI proposes to deliver',suggestedAlternatives:'Suggested alternatives',assumptions:'Assumptions',limitations:'Limitations',omittedScope:'Not included',unsupportedScope:'Unsupported requests'} as Record<string,string>)[key]}</h4><ul>{(display.interpretation[key] as unknown[]).filter((value):value is string=>typeof value==='string').map((value,i)=><li key={i}>{value}</li>)}</ul></section>)}
   {display?.unresolved_ambiguities?.length!==0&&<ul>{display?.unresolved_ambiguities?.map((text,i)=><li key={i}>{text}</li>)}</ul>}
   {display?.questions.map(question=><section key={question.id} className="clarification-panel"><h4>{question.question}</h4><p>{question.reason}</p>{question.suggestions.map(option=><button type="button" key={option.id} disabled={busy||unsavedGoal} onClick={()=>void addAnswer(question,option)}>{option.label}</button>)}{question.allowFreeText&&<><label htmlFor={'ai-answer-'+question.id}>Your answer</label><textarea id={'ai-answer-'+question.id} value={answerDraft(answers,question.id)} disabled={busy} onChange={event=>{setAnswers(previous=>({...previous,[question.id]:event.target.value}));setReviewed(false)}}/><button disabled={busy||unsavedGoal||!(answerDraft(answers,question.id)).trim()} onClick={()=>void addAnswer(question)}>Send answer and update understanding</button></>}</section>)}
   <label htmlFor="ai-refinement">Anything to change or add?</label><textarea id="ai-refinement" value={refinement} disabled={busy} onChange={event=>{setRefinement(event.target.value);setReviewed(false)}} placeholder="For example: focus on monthly costs rather than individual transactions."/><button disabled={busy||unsavedGoal||!refinement.trim()} onClick={()=>void addAnswer()}>Update my requirements</button>
   {!interpretation&&!previewReady?<p role="status">This is an early AI discussion. You can answer its questions, refine your goal or add supporting information. Your requirements have not been confirmed.</p>:confirmed?<p role="status">Your current requirements are confirmed. Changes will need a new AI review and confirmation.</p>:<><p>Your requirements have not been confirmed.</p><label><input type="checkbox" checked={reviewed} disabled={busy} onChange={event=>setReviewed(event.target.checked)}/>I have reviewed this understanding, its questions and assumptions.</label><p>AI may offer optional questions. Confirm only when you are ready to proceed with the understanding shown.</p>{step==='confirm'?<button disabled={busy||unsavedGoal||!canConfirmAIUnderstanding(state,record.semantic_context_version,reviewed,unsavedGoal)||Object.values(answers).some(value=>value.trim())||refinement.trim().length>0} onClick={()=>void confirm()}>Confirm requirements</button>:<button disabled={busy||unsavedGoal||!(canConfirmAIUnderstanding(state,record.semantic_context_version,reviewed,unsavedGoal)||previewReady&&reviewed)||Object.values(answers).some(value=>value.trim())||refinement.trim().length>0} onClick={()=>void continueToConfirmation()}>Continue to confirmation</button>}{!previewReady&&(interpretation?.state!=='READY_FOR_CONFIRMATION'||interpretation.questions.some(question=>question.required))&&<p>AI has not provided an understanding ready for confirmation. Answer its questions or refine your requirements.</p>}</>}
   </>:loaded&&routeKnown&&!busy&&(demo?<>{analysisSaved?<p>The review request was recorded. Reopen the report to check for a saved understanding.</p>:<><p>Review the saved goal and source file with Foundry. You can confirm the resulting requirements before requesting a report.</p><button type="button" disabled={!admin||unsavedGoal} onClick={()=>void analyze()}>Start AI review</button></>}</>:!error&&<p>AI will review your saved goal and supporting information when you open Understanding. No report has been generated yet.</p>)}
   {original&&!summary&&<><label htmlFor="ai-early-answer">Your answer or additional information</label><textarea id="ai-early-answer" value={refinement} disabled={busy} onChange={event=>setRefinement(event.target.value)}/><button disabled={busy||unsavedGoal||!refinement.trim()} onClick={()=>void addAnswer()}>Send answer to AI</button><p>You can continue this conversation or add supporting data. Confirmation is available only when AI provides a current understanding that can be reviewed.</p></>}
   {original&&!summary&&<section aria-label="AI response"><h3>AI response</h3>{original.texts.map((text,i)=><p key={i} style={{whiteSpace:'pre-wrap'}}>{text}</p>)}</section>}
  </section>}
  {step==='generate'&&<section><h3>Generate your report with AI</h3><p>AI uses your confirmed requirements and saved supporting information to create the output. APBRA saves and delivers the returned files unchanged.</p><button disabled={busy||unsavedGoal||!confirmed||!admin||!routeKnown||demo&&(reportStarted||hasReport)} onClick={()=>void generate()}>Generate report</button>{demo&&reportStarted&&!hasReport&&<p>The generation request was recorded. Reopen this report to check for a saved file.</p>}{!confirmed&&<p>Review and confirm the current AI understanding first.</p>}{!admin&&<p>This AI workflow is currently limited to authorized company administrators.</p>}</section>}
  {step==='report'&&<section aria-label="Report downloads">
   <h3>{hasReport?(demo?'Saved report packages':'Saved files returned by AI'):'Your report is not available yet'}</h3>
   {(!demo||!hasReport)&&<p>{hasReport?'These files are retained for the current requirements. APBRA has not certified their business correctness or Power BI compatibility.':'Confirm your requirements and generate a report to receive downloadable files.'}</p>}
   <ul>{displayedReadyOutputs.map(file=><li key={file.id}>
    {demo?<><p>{v10ReportSource(file.v10_provenance)}</p>
     <p>APBRA checked the package structure. Power BI Desktop verification and business acceptance are pending.</p>
     <button type="button" disabled={busy} onClick={()=>void downloadReport(file)}>Download {file.filename}</button>
     <p>Original SHA-256 <code style={{overflowWrap:'anywhere'}}>{file.sha256}</code></p>
     {downloaded===file.sha256&&<p role="status">Download bytes matched the original SHA-256.</p>}
    </>:<a href={requestOutputsApi.download(record.id,file.id)} download>{file.filename}</a>}
   </li>)}</ul>
   {otherFiles.length>0&&<details><summary>Other saved files</summary>
    <p>Earlier or informational files remain available unchanged. They are not presented as a newly generated report.</p>
    <ul>{otherFiles.map(file=><li key={file.id}>
     <a href={requestOutputsApi.download(record.id,file.id)} download>{file.filename}</a>
     {file.delivery_kind==='V10_SUPPORTING_ORIGINAL'&&' (supporting file, report package unverified)'}
    </li>)}</ul>
   </details>}
   {hasReport&&displayedReadyOutputs.length===0&&<p>No current-report file is on this page. Use the page controls to find saved files.</p>}
   {filePage&&<Pagination label="Saved files" total={filePage.total} page={filePage.page} pageSize={filePage.page_size as PageSize} disabled={busy} onPage={number=>void outputPage(number,filePage.page_size as PageSize,filePage.snapshot)} onPageSize={size=>void outputPage(1,size)}/>}
   {!filePage&&outputs.length>0&&<><p>Files acknowledged in this action. Reopen the report to refresh its full saved history.</p><Pagination label="Files just saved" total={acknowledgedPage.total} page={acknowledgedPage.page} pageSize={acknowledgedPage.pageSize} onPage={acknowledgedPage.onPage} onPageSize={acknowledgedPage.onPageSize}/></>}
  </section>}
  <div className="wizard-navigation"><button type="button" className="subtle" disabled={busy||index===0} onClick={()=>setStep(steps[index-1][0])}>Back</button>{step==='goal'&&<button disabled={busy||unsavedGoal} onClick={()=>setStep('information')}>Continue to supporting information</button>}{step==='information'&&<button disabled={busy||unsavedGoal||informationPending} onClick={()=>setStep('understanding')}>{demo?'Review saved information':'Review my requirements with AI'}</button>}{step==='confirm'&&confirmed&&<button disabled={busy} onClick={()=>setStep('generate')}>Continue to generation</button>}{step==='generate'&&hasReport&&<button disabled={busy} onClick={()=>setStep('report')}>View saved files</button>}</div>
 </section></>;
}


function AgentAnswer({value}:{value:string}){
  let parsed:unknown;
  try{parsed=JSON.parse(value)}catch{parsed=null}
  const summary=parsed&&typeof parsed==='object'&&'confirmationSummary' in parsed?parsed.confirmationSummary:null;
  const questions=parsed&&typeof parsed==='object'?('clarificationQuestions' in parsed?parsed.clarificationQuestions:'questions' in parsed?parsed.questions:null):null;
  function render(part:unknown,depth=0):React.ReactNode{
    if(depth>8)return JSON.stringify(part);
    if(Array.isArray(part))return part.length?<ul>{part.map((v,i)=><li key={i}>{render(v,depth+1)}</li>)}</ul>:null;
    if(part&&typeof part==='object')return <dl>{Object.entries(part).map(([key,val])=>
      val==null||Array.isArray(val)&&!val.length?null:<div key={key}><dt><strong>{key.replace(/_/g,' ').replace(/([a-z])([A-Z])/g,'$1 $2').toLowerCase().replace(/^./,c=>c.toUpperCase())}</strong></dt><dd>{render(val,depth+1)}</dd></div>)}</dl>;
    return String(part??'');
  }
  return <div style={{whiteSpace:'pre-wrap',overflowWrap:'anywhere'}}>{summary?<>{render(summary)}{Array.isArray(questions)&&questions.length>0&&<section><h4>Questions from your agent</h4>{questions.map((q,i)=><p key={i}>{typeof q?.question==='string'?q.question:render(q)}</p>)}</section>}<details><summary>Full agent response</summary>{render(parsed)}</details></>:parsed?render(parsed):value}</div>;
}

const actionLayout = {display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(min(100%,12rem),1fr))',overflowWrap:'normal'} as const;

function TenantReportFlow({record,csrfToken,actorRole,goal,initialInformation,visible,unsavedGoal,onContextChanged,onReportReady,onError}:React.ComponentProps<typeof BusinessReportJourney>){
  const [stage,setStage]=useState<Step>(initialInformation?'information':'goal');
  const [session,setSession]=useState<TenantConversation>();
  const [attempt,retrySession]=useState(0);
  const [loadFailed,setLoadFailed]=useState(false);
  const [draft,setDraft]=useState(''),[notice,setNotice]=useState(''),[failure,setFailure]=useState('');
  const [hasData,setHasData]=useState(false);
  const [waiting,setWaiting]=useState(false),[pending,setPending]=useState(false);
  const lock=useRef(false),heading=useRef<HTMLHeadingElement>(null);
  const currentKey=[record.id,record.company_id,record.semantic_context_version,csrfToken].join('/');
  const active=useRef('');
  const viewEpoch=useRef(0);
  React.useLayoutEffect(()=>{
    active.current=visible?currentKey:'';
    return ()=>{active.current='';viewEpoch.current+=1};
  },[currentKey,visible]);
  const matches=(next:TenantConversation)=>active.current===currentKey&&next.case_id===record.id&&next.company_id===record.company_id&&next.context===record.semantic_context_version;
  useEffect(()=>{
    let alive=true;
    setSession(undefined);setLoadFailed(false);
    if(!visible)return;
    setNotice('');setFailure('');
    void tenantReportApi.current(record.id).then(next=>{
      if(!alive||active.current!==currentKey)return;
      if(!matches(next)){setLoadFailed(true);return}
      setSession(next);
      const last=next.turns.at(-1);
      if(!initialInformation&&!pending&&last?.context===next.context){
        setStage(last.sha256?'report':last.action==='confirm'?'generate':'understanding');
      }
    }).catch(error=>{
      if(!alive||active.current!==currentKey)return;
      setLoadFailed(true);
      if(error instanceof ApiError&&[401,403,404].includes(error.status))onError(error);
    });
    return ()=>{alive=false};
  },[currentKey,visible,attempt]);
  const items=session?.turns??[],latest=items.at(-1);
  const versions=items.filter(i=>i.sha256&&i.filename).reverse();
  const ready=versions.length>0;
  useEffect(()=>{onReportReady(ready)},[ready]);
  useEffect(()=>{if(visible)heading.current?.focus()},[stage,visible]);
  const confirmed=latest?.action==='confirm'&&latest.status==='saved'&&latest.context===session?.context;
  const retrying=latest?.action==='generate'&&(latest.status==='failed'||latest.status==='missing');
  const review=retrying?[...items].reverse().find(t=>t.action==='review'):latest;
  const reviewed=review?.action==='review'&&review.status==='saved'&&review.context===session?.context;
  const blocked=!visible||!hasData||session?.context!==record.semantic_context_version||waiting||pending||!!unsavedGoal||!session?.editable||!session?.connected||latest?.status==='pending';
  const changeStage=(next:Step)=>{setStage(next);setNotice('');setFailure('')};
  async function act(action:ReportTurn['action']|'recover',selected?:string){
    if(!session||lock.current||waiting||action!=='restore'&&action!=='recover'&&blocked)return;
    lock.current=true;setWaiting(true);setFailure('');
    setNotice(({review:'Asking your AI agent to review the request…',confirm:'Saving your confirmation…',generate:'Foundry is building your editable report. Keep this page open.',restore:'Restoring the selected version…',recover:'Closing the interrupted attempt…'})[action]);
    try{
      const next=await tenantReportApi.act(session,action,csrfToken,action==='review'?draft.trim():'',selected);
      if(!matches(next))return;
      setSession(next);setDraft('');
      const latestTurn=next.turns.at(-1);
      if(action==='review'||action==='recover')changeStage('understanding');
      else if(action==='confirm')changeStage('generate');
      else if(latestTurn?.sha256)changeStage('report');
      else{changeStage('understanding');setFailure('Foundry replied without an attached project. Ask it to revise the request and try again.')}
    }catch(e){
      if(active.current!==currentKey)return;
      setNotice('');
      setFailure(e instanceof ApiError?e.message:'The result is uncertain. Reopen the request to see what was saved before trying again.');
      try{const saved=await tenantReportApi.current(record.id);if(matches(saved)){setSession(saved);if(saved.turns.at(-1)?.status==="failed")setStage("understanding")}}catch{onError(e)}
    }finally{lock.current=false;setWaiting(false)}
  }
  async function download(file:ReportTurn){
    if(!file.filename||lock.current||!visible)return;
    const initiated=viewEpoch.current;
    lock.current=true;setWaiting(true);setNotice('Retrieving the saved original…');setFailure('');
    try{
      const data=await tenantReportApi.download(record.id,file);
      if(initiated!==viewEpoch.current||active.current!==currentKey)return;
      const href=URL.createObjectURL(data),a=document.createElement('a');
      a.href=href;a.download=file.filename;document.body.appendChild(a);a.click();a.remove();
      window.setTimeout(()=>URL.revokeObjectURL(href),30000);
      setNotice('Download started for version '+file.version+'.');
    }catch{if(initiated!==viewEpoch.current||active.current!==currentKey)return;setNotice('');setFailure('The original could not be downloaded. Reopen your request and check access.')}
    finally{lock.current=false;setWaiting(false)}
  }
  function entry(t:ReportTurn){
    return <article key={t.id} style={{overflowWrap:'anywhere'}}>
      <p><strong>{t.action==='confirm'?'Confirmation':t.action==='generate'?'Generation':'Request'}</strong></p>
      <p style={{whiteSpace:'pre-wrap'}}>{t.message}</p>
      {t.answer&&<><p><strong>AI agent</strong></p><AgentAnswer value={t.answer}/></>}
      {t.status==='failed'&&<p>This attempt did not finish. Your previous versions are still available.</p>}
      {t.status==='missing'&&<p>No project was attached.</p>}
    </article>;
  }
  const currentStep=steps.findIndex(([key])=>key===stage);
  return <section className="report-wizard business-report-journey" aria-label="Create your report" aria-busy={waiting}>
    <nav aria-label="Report steps"><ol className="journey-steps">{steps.map(([key,label],i)=>
      <li key={key} className={key===stage?'active':'available'}>
        <button type="button" aria-current={stage===key?'step':undefined}
          disabled={waiting||pending&&key!=='information'||key==='confirm'&&!reviewed||key==='generate'&&!confirmed||key==='report'&&!ready}
          onClick={()=>changeStage(key)}><span className="step-number" aria-hidden="true">{i+1}</span><strong>{label}</strong></button></li>)}</ol></nav>
    <div className="wizard-step-heading"><span className="eyebrow">Step {currentStep+1} of {steps.length}</span>
      <h2 ref={heading} tabIndex={-1}>{steps[currentStep][1]}</h2></div>
    {!session&&(loadFailed
      ? <p role="alert">We couldn’t open the conversation. <button type="button" onClick={()=>retrySession(n=>n+1)}>Retry loading conversation</button></p>
      : <p role="status">Loading your conversation…</p>)}
    {unsavedGoal&&<p role="status">Save the changed goal before requesting a review.</p>}
    {notice&&<p role="status" className="state-callout info">{notice}</p>}
    {failure&&<p role="alert" className="state-callout danger">{failure}</p>}
    <div hidden={stage!=='goal'}>{goal}</div>
    <div hidden={stage!=='information'}><DurableConversation record={record} csrfToken={csrfToken} actorRole={actorRole} visibleStep="information" businessInformationOnly tenantCsvOnly onDataChange={setHasData} onInformationPendingChange={setPending} onContextChanged={onContextChanged} onError={onError}/></div>
    {stage!=='report'&&session&&!session.connected&&<p className="state-callout warning">To request AI review, check the connection in Administration → Tenant settings → AI agent.</p>}
    {latest?.status==='pending'&&!waiting&&<p role="status">{session?.recoverable?<><span>This attempt exceeded the connection time limit. You can close it without sending another request.</span> <button type="button" onClick={()=>void act('recover')}>Close interrupted attempt</button></>:'This request is already being processed. Reopen it to check the result.'}</p>}
    {stage==='understanding'&&<section aria-label="AI understanding">
      <h3>Conversation with your AI agent</h3>
      {items.length>1&&<details><summary>Earlier conversation ({items.length-1})</summary>{items.slice(0,-1).map(entry)}</details>}
      {latest&&entry(latest)}
      <label>Clarification or change<textarea rows={3} value={draft} onChange={e=>setDraft(e.target.value)} disabled={waiting} placeholder="Describe the changes you would like, or answer the agent’s questions."/></label>
      <div className="wizard-navigation" style={actionLayout}>
        <button type="button" className="subtle" disabled={blocked||!!reviewed&&!draft.trim()} onClick={()=>void act('review')}>{draft.trim()?'Send to AI':'Review my requirements with AI'}</button>
        {reviewed&&<button type="button" disabled={blocked||!!draft.trim()} onClick={()=>changeStage('confirm')}>Review and confirm</button>}
        {confirmed&&<button type="button" disabled={blocked||!!draft.trim()} onClick={()=>changeStage('generate')}>Continue to generation</button>}
      </div>
    </section>}
    {stage==='confirm'&&reviewed&&<section><h3>Review the agent’s understanding</h3><AgentAnswer value={review.answer}/>
      <div className="wizard-navigation" style={actionLayout}><button type="button" className="subtle" onClick={()=>changeStage('understanding')}>Request changes</button>
      <button type="button" disabled={blocked||!!draft.trim()} onClick={()=>void act('confirm')}>Confirm requirements</button></div></section>}
    {stage==='generate'&&confirmed&&<section><p>Your requirements are confirmed. Foundry will use this conversation and the saved data to create an editable Power BI project.</p>
      <button type="button" disabled={blocked||!!draft.trim()} onClick={()=>void act('generate')}>Generate report</button></section>}
    {stage==='report'&&<section aria-label="Saved report versions"><h3>Your editable Power BI project</h3>
      <p>Extract the ZIP, open the .pbip file in Power BI Desktop and select Refresh on first open.</p>
      {versions[0]&&<article style={{overflowWrap:'anywhere'}}>
        <h4>Version {versions[0].version} · {versions[0].filename}</h4>
        <div className="wizard-navigation" style={actionLayout}>
          <button type="button" disabled={waiting} onClick={()=>void download(versions[0])}>Download original</button>
          <button type="button" className="subtle" disabled={waiting} onClick={()=>changeStage('understanding')}>{session?.editable?'Request changes':'View conversation'}</button>
        </div>
      </article>}
      {versions.length>1&&<details style={{marginTop:'1rem'}}><summary>Previous versions ({versions.length-1})</summary>
        {versions.slice(1).map(v=><article key={v.id} style={{overflowWrap:'anywhere'}}>
          <h4>Version {v.version} · {v.filename} · {v.bytes?.toLocaleString()} bytes</h4>
          <div className="wizard-navigation" style={actionLayout}>
            <button type="button" disabled={waiting} onClick={()=>void download(v)}>Download version {v.version}</button>
            {session?.editable&&<button type="button" className="subtle" disabled={waiting||pending||!!unsavedGoal} onClick={()=>void act('restore',v.id)}>Restore version {v.version} as a new version</button>}
          </div>
        </article>)}
      </details>}
    </section>}
    {(stage==='goal'||stage==='information')&&<div className="wizard-navigation" style={actionLayout}>
      {stage==='goal'&&<button type="button" disabled={waiting||unsavedGoal} onClick={()=>changeStage('information')}>Continue to supporting information</button>}
      {stage==='information'&&<button type="button" disabled={blocked} onClick={()=>void act('review')}>Review my requirements with AI</button>}
    </div>}
  </section>;
}
