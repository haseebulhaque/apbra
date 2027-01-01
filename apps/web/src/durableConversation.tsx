import {Pagination,usePagedItems} from './AdminUI';
import {TenantTime} from './TenantDateTime';
import React,{useEffect,useRef,useState} from 'react';
import {ApiError,acceptanceApi,capabilitiesApi,conversationApi,evidenceApi,referenceMaterialApi,type AcceptanceState,type CaseRecord,type ConversationEvent,type DurableQuestion,type EvidenceItem,type ReferenceMaterial,type UploadCapabilities} from './api';
import {DurableGeneration} from './durableGeneration';

const emptyAcceptance:AcceptanceState={interpretation:null,confirmed_contract:null};
const eventLabel=(kind:ConversationEvent['kind'])=>({
  USER_MESSAGE:'Additional requirement',RAW_ANSWER:'Your answer',CORRECTION:'Correction',
  CLARIFICATION_CYCLE_STARTED:'Further clarification',
  CLARIFICATION_QUESTION:'Question',AI_ANALYSIS:'Understanding',
  ALTERNATIVE_PROPOSED:'Suggested alternative',
  ALTERNATIVE_ACCEPTED:'Accepted alternative',
  ALTERNATIVE_DECLINED:'Declined alternative',
}[kind]);
const eventText=(event:ConversationEvent)=>{
  const payload=event.payload;
  if(typeof payload.text==='string')return payload.text;
  if(typeof payload.rawAnswer==='string')return payload.rawAnswer;
  if(typeof payload.label==='string')return payload.label;
  return 'Saved report requirement';
};
type PendingFile={id:string;file:File;kind:'DATA_SOURCE'|'REFERENCE_MATERIAL';status:'READY'|'UPLOADING'|'FAILED'|'INVALID';error?:string};

export function fileSelection(file:File,limits:UploadCapabilities,tenantCsvOnly:boolean,dataOnly:boolean){
  const extension=file.name.includes('.')?file.name.split('.').at(-1)?.toUpperCase():'';
  const data=!!extension&&limits.data_extensions.includes(extension);
  const reference=!!extension&&!dataOnly&&!tenantCsvOnly&&limits.reference_extensions.includes(extension);
  const kind:PendingFile['kind']=reference&&!data?'REFERENCE_MATERIAL':'DATA_SOURCE';
  if(tenantCsvOnly&&(!data||extension!=='CSV'))return {kind,error:'Choose a UTF-8 CSV file. Export Excel sheets as CSV first.'};
  if(!data&&!reference)return {kind,error:'This file type is not supported.'};
  if(file.size>limits.max_file_bytes)return {kind,error:'This file exceeds the upload size limit.'};
  return {kind,error:undefined};
}

export async function readableCsv(file:File){
  const bytes=await file.arrayBuffer();
  if(!bytes.byteLength)return false;
  try{return !new TextDecoder('utf-8',{fatal:true}).decode(bytes).includes('\0')}
  catch{return false}
}

export function DurableConversation({record,csrfToken,actorRole='MEMBER',visibleStep,businessInformationOnly=false,tenantCsvOnly=false,onDataChange,onInformationPendingChange,onContextChanged,onReportReady,onError}:{record:CaseRecord;csrfToken:string;actorRole?:string;visibleStep?:'information'|'understanding'|'confirm'|'build'|'report';businessInformationOnly?:boolean;tenantCsvOnly?:boolean;onDataChange?:(ready:boolean)=>void;onInformationPendingChange?:(pending:boolean)=>void;onContextChanged:(version:number)=>void;onReportReady?:(ready:boolean)=>void;onError:(error:unknown)=>void}){
  const [events,setEvents]=useState<ConversationEvent[]>([]);
  const [evidence,setEvidence]=useState<EvidenceItem[]>([]);
  const [references,setReferences]=useState<ReferenceMaterial[]>([]);
  const eventPage=usePagedItems(events,record.company_id+':'+record.id+':'+csrfToken);
  const evidencePage=usePagedItems(evidence,record.company_id+':'+record.id+':'+csrfToken);
  const referencePage=usePagedItems(references,record.company_id+':'+record.id+':'+csrfToken);
  const [capabilities,setCapabilities]=useState<UploadCapabilities|null>(null);
  const [loadAttempt,retryLoad]=useState(0);
  const [loadState,setLoadState]=useState<'loading'|'ready'|'failed'>('loading');
  const waitingForData=tenantCsvOnly&&loadState!=='ready';
  const [selectionError,setSelectionError]=useState('');
  const [pendingFiles,setPendingFiles]=useState<PendingFile[]>([]);
  const [dragging,setDragging]=useState(false);
  const [acceptance,setAcceptance]=useState<AcceptanceState>(emptyAcceptance);
  const [message,setMessage]=useState('');
  const [answer,setAnswer]=useState('');
  const [contextVersion,setContextVersion]=useState(record.semantic_context_version);
  const [busy,setBusy]=useState(false);
  const [busyStep,setBusyStep]=useState<string|null>(null);
  const [actionError,setActionError]=useState('');
  const [reportReady,setReportReady]=useState(false);
  const fileRef=useRef<HTMLInputElement>(null);
  const refreshGeneration=useRef(0);
  const caseIdRef=useRef(record.id);
  const contextVersionRef=useRef(record.semantic_context_version);
  const messageCommand=useRef<{text:string;key:string}|null>(null);
  const answerCommand=useRef<{signature:string;key:string}|null>(null);
  const refinementCommand=useRef<{text:string;key:string}|null>(null);
  const uploadLifetime=useRef(0),uploadCommand=useRef<symbol|null>(null);
  useEffect(()=>()=>{uploadLifetime.current+=1;uploadCommand.current=null},[record.id]);

  useEffect(()=>{
    onDataChange?.(!waitingForData&&evidence.length>0&&evidence.every(item=>item.format==='CSV'));
  },[evidence,waitingForData,onDataChange]);
  useEffect(()=>{onInformationPendingChange?.(busy||!!selectionError||pendingFiles.length>0||message.trim().length>0)},[busy,selectionError,pendingFiles.length,message,onInformationPendingChange]);

  const refresh=async()=>{
    const generation=++refreshGeneration.current;
    const [transcript,items,referenceItems,state]=await Promise.all([
      conversationApi.list(record.id),evidenceApi.list(record.id),referenceMaterialApi.list(record.id),acceptanceApi.state(record.id),
    ]);
    if(generation!==refreshGeneration.current)return;
    setEvents(transcript.items);
    setEvidence(items.items);
    setReferences(referenceItems.items);
    setAcceptance(state);
  };
  useEffect(()=>{
    setPendingFiles([]);
    setSelectionError('');
    setMessage('');
    setAnswer('');
    messageCommand.current=null;
    answerCommand.current=null;
    refinementCommand.current=null;
  },[record.id]);
  useEffect(()=>{
    caseIdRef.current=record.id;
    contextVersionRef.current=record.semantic_context_version;
    setActionError('');
    setContextVersion(record.semantic_context_version);
    setReportReady(false);
    onReportReady?.(false);
    let current=true;
    const load=refresh();
    const limits=capabilitiesApi.uploads();
    if(tenantCsvOnly){
      setLoadState('loading');
      setCapabilities(null);
      void Promise.all([load,limits]).then(([,allowed])=>{
        if(!current)return;
        setCapabilities(allowed);
        setLoadState('ready');
      }).catch(error=>{
        if(!current)return;
        setLoadState('failed');
        if(error instanceof ApiError&&[401,403,404].includes(error.status))onError(error);
      });
    }else{
      void load.catch(error=>{if(current)onError(error)});
      void limits.then(value=>{if(current)setCapabilities(value)}).catch(error=>{if(current)onError(error)});
    }
    return()=>{current=false;refreshGeneration.current+=1};
  },[record.id,record.semantic_context_version,tenantCsvOnly,loadAttempt]);
  const operationIsCurrent=(caseId:string,version:number)=>caseIdRef.current===caseId&&contextVersionRef.current===version;
  const changed=(next:number)=>{
    contextVersionRef.current=next;
    setContextVersion(next);
    setAcceptance(current=>current.interpretation||current.confirmed_contract?{
      interpretation:current.interpretation?{...current.interpretation,current:false}:null,
      confirmed_contract:current.confirmed_contract?{...current.confirmed_contract,current:false}:null,
    }:current);
    onContextChanged(next);
  };

  async function addMessage(){
    const text=message.trim();
    if(!text)return;
    if(!messageCommand.current||messageCommand.current.text!==text)messageCommand.current={text,key:crypto.randomUUID()};
    refreshGeneration.current+=1;
    setBusy(true);
    setBusyStep('Saving your additional requirements');
    try{
      const caseId=record.id,current=contextVersionRef.current;
      const event=await conversationApi.append(caseId,'USER_MESSAGE',{text},current,messageCommand.current.key,csrfToken);
      const next=event.semantic_context_version??current;
      if(!operationIsCurrent(caseId,current))return;
      setEvents(items=>items.some(item=>item.id===event.id)?items:[...items,event]);
      changed(next);
      setMessage('');
      messageCommand.current=null;
    }catch(error){onError(error)}finally{setBusy(false);setBusyStep(null)}
  }

  function selectFiles(files:File[]){
    if(!capabilities||!files.length||busy||uploadCommand.current)return;
    const room=Math.max(0,capabilities.max_files_per_selection-pendingFiles.length);
    if(tenantCsvOnly&&files.length>room){
      setSelectionError('None of these '+files.length+' files were added. Select up to '+
        capabilities.max_files_per_selection+' at a time, including files already waiting.');
      if(fileRef.current)fileRef.current.value='';
      return;
    }
    setSelectionError('');
    const accepted:PendingFile[]=[];
    for(const file of files.slice(0,room)){
      const {kind,error}=fileSelection(file,capabilities,tenantCsvOnly,businessInformationOnly);
      if(error&&!tenantCsvOnly){onError(new Error(file.name+' — '+error));continue}
      accepted.push({id:crypto.randomUUID(),file,kind,status:error?'INVALID':'READY',error});
    }
    setPendingFiles(current=>[...current,...accepted]);
    if(files.length>room)onError(new Error(`Select no more than ${capabilities.max_files_per_selection} files at a time.`));
    if(fileRef.current)fileRef.current.value='';
  }

  async function uploadSelected(){
    if(waitingForData||!pendingFiles.length||uploadCommand.current!==null)return;
    const lifetime=uploadLifetime.current,caseId=record.id,command=Symbol('upload');
    uploadCommand.current=command;
    refreshGeneration.current+=1;
    setBusy(true);
    setBusyStep('Saving and checking selected files');
    const beforeVersion=contextVersionRef.current;let version=beforeVersion;
    const current=()=>uploadLifetime.current===lifetime&&uploadCommand.current===command&&caseIdRef.current===caseId;
    try{
      for(const pending of pendingFiles){
        if(!current())return;
        if(pending.status==='INVALID'||(tenantCsvOnly&&hasFailures&&pending.status!=='FAILED'))continue;
        setPendingFiles(items=>items.map(item=>item.id===pending.id?{...item,status:'UPLOADING',error:undefined}:item));
        try{
          if(tenantCsvOnly){
            const valid=await readableCsv(pending.file);
            if(!current())return;
            if(!valid){
              setPendingFiles(items=>items.map(item=>item.id===pending.id
                ?{...item,status:'INVALID',error:'Save this file as UTF-8 CSV and select it again.'}:item));
              continue;
            }
          }
          if(pending.kind==='DATA_SOURCE'){
            const item=await evidenceApi.add(caseId,pending.file,version,csrfToken);
            if(!current())return;
            version=item.semantic_context_version??version;setEvidence(items=>items.some(existing=>existing.id===item.id)?items:[...items,item]);
          }else{
            const item=await referenceMaterialApi.add(caseId,pending.file,version,csrfToken);
            if(!current())return;
            version=item.semantic_context_version??version;setReferences(items=>items.some(existing=>existing.id===item.id)?items:[...items,item]);
          }
          contextVersionRef.current=version;setPendingFiles(items=>items.filter(item=>item.id!==pending.id));
        }catch(error){
          if(!current())return;
          const message=error instanceof Error?error.message:'Upload failed.';
          setPendingFiles(items=>items.map(item=>item.id===pending.id?{...item,status:'FAILED',error:message}:item));onError(error);
          if(error instanceof ApiError&&(error.status===401||error.status===403)){
            if(error.status===403&&version!==beforeVersion&&current())changed(version);
            return;
          }
        }
      }
      if(current()&&version!==beforeVersion)changed(version);
    }finally{
      if(uploadLifetime.current===lifetime&&uploadCommand.current===command){uploadCommand.current=null;setBusy(false);setBusyStep(null)}
    }
  }

  async function prepare(){
    setBusy(true);
    setBusyStep('Checking your information and preparing the understanding');
    setActionError('');
    try{
      const caseId=record.id,current=contextVersionRef.current;
      const interpretation=await acceptanceApi.prepare(caseId,current,csrfToken);
      if(operationIsCurrent(caseId,current))setAcceptance({...await acceptanceApi.state(caseId),interpretation,confirmed_contract:null});
    }catch(error){setActionError('The understanding could not be completed. Your saved request and files remain available. Review the error, then retry only when the required capability and budget are available. No requirements were confirmed.');onError(error)}finally{setBusy(false);setBusyStep(null)}
  }

  async function submitAnswer(question:DurableQuestion,input:{rawAnswer:string;suggestionId?:string;decision:'ACCEPT'|'DECLINE'|'FREE_TEXT'}){
    const rawAnswer=input.rawAnswer.trim(),interpretation=acceptance.interpretation;
    if(!rawAnswer||!interpretation?.current)return;
    const payload={questionId:question.id,interpretationId:interpretation.id,rawAnswer,suggestionId:input.suggestionId??'',decision:input.decision};
    const signature=JSON.stringify(payload);
    if(!answerCommand.current||answerCommand.current.signature!==signature)answerCommand.current={signature,key:crypto.randomUUID()};
    refreshGeneration.current+=1;
    setBusy(true);
    setBusyStep('Saving your answer and refreshing the understanding');
    try{
      const caseId=record.id,current=contextVersionRef.current;
      const event=await conversationApi.append(caseId,'RAW_ANSWER',payload,current,answerCommand.current.key,csrfToken);
      const next=event.semantic_context_version??current;
      if(!operationIsCurrent(caseId,current))return;
      answerCommand.current=null;
      changed(next);
      setAnswer('');
      const nextInterpretation=await acceptanceApi.prepare(caseId,next,csrfToken);
      if(!operationIsCurrent(caseId,next))return;
      setAcceptance({...await acceptanceApi.state(caseId),interpretation:nextInterpretation,confirmed_contract:null});
      const transcript=await conversationApi.list(caseId);
      if(operationIsCurrent(caseId,next))setEvents(transcript.items);
    }catch(error){onError(error)}finally{setBusy(false);setBusyStep(null)}
  }

  async function confirm(){
    const interpretation=acceptance.interpretation;
    if(!interpretation?.current)return;
    setBusy(true);
    setBusyStep('Confirming the current understanding');
    try{
      const caseId=record.id,current=contextVersionRef.current;
      const contract=await acceptanceApi.confirm(caseId,interpretation.id,current,csrfToken);
      if(operationIsCurrent(caseId,current))setAcceptance({
        ...acceptance,interpretation:{...interpretation,state:'CONFIRMED'},confirmed_contract:contract,
      });
    }catch(error){onError(error)}finally{setBusy(false);setBusyStep(null)}
  }

  async function refine(){
    const enhancement=message.trim();
    if(!refinementCommand.current||refinementCommand.current.text!==enhancement)refinementCommand.current={text:enhancement,key:crypto.randomUUID()};
    setBusy(true);
    setBusyStep('Enhancing and rechecking the understanding');
    try{
      const caseId=record.id,current=contextVersionRef.current;
      const result=await acceptanceApi.refine(caseId,current,enhancement,refinementCommand.current.key,csrfToken);
      if(!operationIsCurrent(caseId,current))return;
      refinementCommand.current=null;
      changed(result.semantic_context_version);
      setMessage('');
      const next=await acceptanceApi.prepare(caseId,result.semantic_context_version,csrfToken);
      if(operationIsCurrent(caseId,result.semantic_context_version)){
        const transcript=await conversationApi.list(caseId);
        setEvents(transcript.items);
        setAcceptance({interpretation:next,confirmed_contract:null,clarification:(await acceptanceApi.state(caseId)).clarification});
      }
    }catch(error){onError(error)}finally{setBusy(false);setBusyStep(null)}
  }

  const interpretation=acceptance.interpretation;
  const summary=interpretation?.confirmation_summary;
  const stale=Boolean(interpretation&&!interpretation.current);
  const hasFailures=pendingFiles.some(item=>item.status==='FAILED');
  const canUpload=pendingFiles.some(item=>item.status==='READY'||item.status==='FAILED');
  const pendingQuestions=interpretation?.questions??[];
  const question=pendingQuestions[0];
  const clarification=acceptance.clarification;
  const canRefine=Boolean(clarification?.clarification_enabled&&!clarification.overall_limit_reached);
  const disclosedScope=interpretation?.interpretation??{};
  const scopeItems=(key:string)=>Array.isArray(disclosedScope[key])?(disclosedScope[key] as unknown[]).filter((item):item is string=>typeof item==='string'):[];
  const stage=reportReady?5:acceptance.confirmed_contract?.current?4:summary&&!stale&&interpretation?.state==='READY_FOR_CONFIRMATION'?3:summary&&!stale||evidence.length?2:events.length?1:0;
  const stages=['Goal','Information','Understanding','Confirm','Build','Report'];

  return <section className="durable-conversation" aria-label="Your report journey">
    <div className="journey-heading" hidden={Boolean(visibleStep)}><div><span className="eyebrow">Your report journey</span><h2>Create your report</h2><p>Each step stays with this private report. Review the meaning before any build begins.</p></div><span className="status-badge status-info">Private and saved</span></div>
    {busyStep&&<div className="state-callout info journey-progress" role="status" aria-live="polite"><span className="processing-spinner" aria-hidden="true"/><div><strong>{busyStep}…</strong><p>Keep this page open. A report is available only after the later build and validation steps succeed.</p></div></div>}
    {actionError&&<div className="state-callout danger" role="alert"><strong>Understanding not completed</strong><p>{actionError}</p></div>}
    <ol hidden={Boolean(visibleStep)} className="journey-steps" aria-label="Report journey">{stages.map((label,index)=><li key={label} className={index===stage?'active':index<stage?'complete':'unavailable'} aria-current={index===stage?'step':undefined} aria-disabled={index>stage||undefined}><span className="step-number" aria-hidden="true">{index<stage?'✓':index+1}</span><span className="step-copy"><small>{index<stage?'Complete':index===stage?stale&&index>=2?'Needs review':'Current':'Unavailable'}</small><strong>{label}</strong></span></li>)}</ol>
    <div className="journey-section-title" hidden={Boolean(visibleStep)}><div><span className="eyebrow">Working together</span><h3>Shape your report</h3><p>Explain what you need, add supporting information, then confirm that the understanding matches your goal.</p></div></div>
    <section hidden={Boolean(visibleStep&&visibleStep!=='information')} className="conversation-step" aria-label="Report requirements">
      <div className="step-heading"><span className="step-icon" aria-hidden="true">✎</span><div><span className="eyebrow">Report requirements</span><h4>Tell us what else this report should cover</h4><p>Add priorities, business definitions, rules or corrections in everyday language. APBRA keeps the original request unchanged.</p></div></div>
      <div className="conversation-events" aria-live="polite">{events.length===0?<p className="quiet-empty">No additional requirements yet. Add detail only when it helps explain your goal.</p>:<ol>{eventPage.items.map(event=><li key={event.id}><strong>{eventLabel(event.kind)}</strong><p>{eventText(event)}</p></li>)}</ol>}<Pagination label="Saved requirements" total={eventPage.total} page={eventPage.page} pageSize={eventPage.pageSize} onPage={eventPage.onPage} onPageSize={eventPage.onPageSize}/></div>
      <div className="message-composer"><label htmlFor={'case-message-'+record.id}>Add more requirements</label><textarea id={'case-message-'+record.id} rows={3} maxLength={12000} placeholder="For example: include monthly trends and let managers filter by region…" value={message} onChange={event=>setMessage(event.target.value)}/><div className="composer-footer"><span>Saved with this private report request</span><button disabled={busy||waitingForData||!message.trim()} onClick={()=>void addMessage()}>Add to report requirements <span aria-hidden="true">→</span></button></div></div>
    </section>
    <section hidden={Boolean(visibleStep&&visibleStep!=='information')} className="evidence-step" aria-label="Supporting information">
      <div className="step-heading"><span className="step-icon" aria-hidden="true">▦</span><div><span className="eyebrow">Information</span><h4>Data and reference material</h4><p>{tenantCsvOnly?'Add UTF-8 CSV files with column headings. For Excel data, export each sheet as a separate CSV.':businessInformationOnly?'Add CSV or Excel (XLSX) files containing the figures you want AI to use. Include relevant columns, dates and definitions. For example, upload monthly sales or service-request data; add business context above. Other document formats are planned for a later phase.':'Use CSV or XLSX as calculation data. Add screenshots, mock-ups, diagrams or sketches as reference material; images are never treated as calculation data.'}</p></div></div>
      {tenantCsvOnly&&loadState==='failed'&&<div role="alert" className="state-callout warning">
        <p>We couldn’t load the saved files or upload settings. Your selection is still here.</p>
        <button type="button" onClick={()=>retryLoad(n=>n+1)}>Retry loading supporting information</button>
      </div>}
      <input ref={fileRef} id={'case-evidence-'+record.id} className="sr-only file-input" type="file" multiple accept={tenantCsvOnly?'.csv':capabilities?[...capabilities.data_extensions,...(businessInformationOnly?[]:capabilities.reference_extensions)].map(item=>'.'+item.toLowerCase()).join(','):undefined} disabled={busy||!capabilities} onChange={event=>selectFiles(Array.from(event.target.files??[]))}/>
      <div className={'evidence-upload '+(dragging?'is-dragging':'')} role="button" tabIndex={0} aria-label={tenantCsvOnly?'Add CSV files':'Add data sources or reference material'} aria-disabled={busy||!capabilities} onKeyDown={event=>{if(event.key==='Enter'||event.key===' '){event.preventDefault();fileRef.current?.click()}}} onDragEnter={event=>{event.preventDefault();setDragging(true)}} onDragOver={event=>event.preventDefault()} onDragLeave={()=>setDragging(false)} onDrop={event=>{event.preventDefault();setDragging(false);selectFiles(Array.from(event.dataTransfer.files))}}><span className="upload-symbol" aria-hidden="true">↑</span><div><strong>Drop files here or browse</strong><small>{capabilities?`${tenantCsvOnly?'UTF-8 CSV':capabilities.data_extensions.join(', ')}${businessInformationOnly?' files':' data · '+capabilities.reference_extensions.join(', ')+' reference'} · up to ${capabilities.max_files_per_selection} at once`:waitingForData&&loadState==='failed'?'Upload settings unavailable':'Loading allowed file types…'}</small></div><label className="upload-button" htmlFor={'case-evidence-'+record.id}>Browse files</label></div>
      {selectionError&&<div className="state-callout warning" role="alert">
        <p>{selectionError}</p>
        <button type="button" disabled={busy} onClick={()=>setSelectionError('')}>Discard this selection</button>
      </div>}
      {pendingFiles.length>0&&<div className="pending-files" aria-live="polite"><div className="pending-files-heading"><strong>{hasFailures?'Some files need attention':canUpload?'Ready to add':'Remove unsupported files'}</strong>
        {canUpload&&<button type="button" disabled={busy||waitingForData} onClick={()=>void uploadSelected()}>{busy?'Adding files…':hasFailures?'Retry failed uploads':'Add selected files'}</button>}</div><ul>{pendingFiles.map(item=><li key={item.id}><div><strong style={{overflowWrap:'anywhere'}}>{item.file.name}</strong><small>{item.kind==='DATA_SOURCE'?'Data source':'Reference material'} · {(item.file.size/1024).toFixed(1)} KB · {item.status.toLowerCase()}</small>{item.error&&<span role="alert">{item.error}</span>}</div><button className="subtle" disabled={busy||item.status==='UPLOADING'} onClick={()=>setPendingFiles(current=>current.filter(file=>file.id!==item.id))}>Remove</button></li>)}</ul></div>}
      {(evidence.length>0||references.length>0)?<div className="evidence-attached"><span className="status-badge status-success">{evidence.length+references.length} saved</span><ul>{evidencePage.items.map(item=><li key={item.id}><span aria-hidden="true">▦</span><div><strong>{item.filename}</strong><small>Data source · {item.format} · {item.observed_schema.tables.length} table{item.observed_schema.tables.length===1?'':'s'}</small></div>{!businessInformationOnly&&<details className="expert-details"><summary>Source details</summary><ul>{item.observed_schema.tables.map(table=><li key={table.name}>{table.name} · {table.rowCount} row{table.rowCount===1?'':'s'} · {table.columns.map(column=>column.name+' ('+column.type+')').join(', ')}</li>)}</ul></details>}</li>)}</ul><Pagination label="Supporting data files" total={evidencePage.total} page={evidencePage.page} pageSize={evidencePage.pageSize} onPage={evidencePage.onPage} onPageSize={evidencePage.onPageSize}/><ul>{referencePage.items.map(item=><li key={item.id}><span aria-hidden="true">▧</span><div><strong>{item.filename}</strong><small>Reference material · {item.interpretation_state==='NOT_INTERPRETED'?'Saved, visual meaning not interpreted':'Qualified visual interpretation available'}</small></div></li>)}</ul>{references.length>0&&<Pagination label="Reference material" total={referencePage.total} page={referencePage.page} pageSize={referencePage.pageSize} onPage={referencePage.onPage} onPageSize={referencePage.onPageSize}/>}</div>:<p className="evidence-note">{tenantCsvOnly?'Save at least one UTF-8 CSV before requesting AI review.':businessInformationOnly?'Supporting information is optional. AI will review your saved goal and ask for any details it needs.':'No supporting information saved yet. Confirmation requires a qualified data source; reference images are optional.'}</p>}
    </section>
    <section hidden={Boolean(visibleStep&&!['understanding','confirm'].includes(visibleStep))} aria-busy={busy} className="acceptance-panel" aria-label="Review the understanding">
      <div className="step-heading"><span className="step-icon" aria-hidden="true">◇</span><div><span className="eyebrow">Review and confirm</span><h4>{visibleStep==='confirm'?'Review and confirm':'Here’s what APBRA understands'}</h4><p>Check the business meaning before confirming this exact version.</p></div></div>
      {stale&&<p role="status" className="state-callout warning"><strong>Reconfirmation required.</strong> The request, conversation or evidence changed after this understanding was prepared.</p>}
      {summary&&!stale?<div className="understanding-summary"><div className="understanding-objective"><span className="eyebrow">Here’s what APBRA understands</span><strong>{summary.objective}</strong></div><div className="understanding-grid">{([{title:'Business questions',items:summary.businessQuestions},{title:'Measures',items:summary.kpiDefinitions},{title:'Scope and timing',items:summary.scopeAndTime},{title:'Ways to explore',items:summary.dimensionsAndFilters}] as const).filter(group=>group.items.length>0).map(group=><div key={group.title}><h5>{group.title}</h5><ul>{group.items.map((item,index)=><li key={index+'-'+item}>{item}</li>)}</ul></div>)}</div><p className="supporting-copy">Review the accepted assumptions, limits and supported scope before proceeding. Optional questions do not prevent acceptance.</p>{['HUMAN_REVIEW_REQUIRED','UNSUPPORTED','OUT_OF_SCOPE'].includes(interpretation?.state??'')&&<div className="state-callout warning" role="status"><strong>Expert assistance is recommended</strong><p>APBRA cannot safely continue automatically with the current meaning. Your requirements and supporting information remain saved.</p></div>}</div>:<div className="understanding-empty"><span aria-hidden="true">◇</span><p>Prepare an understanding after adding supported information. APBRA may suggest optional refinements.</p></div>}
      {summary&&!stale&&['requestedScope','deliverableScope','unsupportedScope','omittedScope','limitations','suggestedAlternatives','assumptions'].some(key=>scopeItems(key).length>0)&&<div className="understanding-grid" aria-label="Disclosed report scope">{([['requestedScope','Requested scope'],['deliverableScope','What this candidate can deliver'],['unsupportedScope','Unsupported scope'],['omittedScope','Omitted scope'],['limitations','Limitations'],['suggestedAlternatives','Suggested alternatives'],['assumptions','Assumptions']] as const).filter(([key])=>scopeItems(key).length>0).map(([key,label])=><div key={key}><h5>{label}</h5><ul>{scopeItems(key).map((item,index)=><li key={`${key}-${index}`}>{item}</li>)}</ul></div>)}</div>}
      {summary&&!stale&&Boolean(interpretation?.unresolved_ambiguities?.length)&&<div className="state-callout warning" role="status"><strong>Draft assumptions to inspect</strong><p>These business uncertainties do not prevent an editable first draft.</p><ul>{interpretation?.unresolved_ambiguities.map((item,index)=><li key={index}>{item}</li>)}</ul></div>}
      {question&&!stale&&<div className="clarification-panel"><p><strong>Optional refinement{pendingQuestions.length>1?'s':''}</strong> · You can accept the current understanding without answering.</p><p>{question.question}</p><p>{question.reason}</p>{question.suggestions.length>0&&<div>{question.suggestions.map(option=><button key={option.id} disabled={busy||Boolean(clarification?.overall_limit_reached)} onClick={()=>void submitAnswer(question,{rawAnswer:option.label,suggestionId:option.id,decision:'ACCEPT'})}>{option.label}</button>)}</div>}{question.allowFreeText&&<><label htmlFor={'clarification-answer-'+record.id}>Answer in business language</label><textarea id={'clarification-answer-'+record.id} rows={3} maxLength={capabilities?.max_answer_characters} value={answer} onChange={event=>setAnswer(event.target.value)}/><button disabled={busy||!answer.trim()||Boolean(clarification?.overall_limit_reached)} onClick={()=>void submitAnswer(question,{rawAnswer:answer,decision:'FREE_TEXT'})}>Save answer and update understanding</button></>}</div>}
      {clarification&&<p role="status" className="supporting-copy">Clarification cycle {clarification.cycle_number||1}: {clarification.rounds_used_in_cycle} of {clarification.max_rounds_per_cycle??'—'} turns · {clarification.rounds_used_overall} of {clarification.max_rounds_overall??'—'} overall.{clarification.overall_limit_reached?' Further AI clarification is unavailable; you can still accept the current understanding or ask an expert.':clarification.per_cycle_limit_reached?' Start a new cycle to enhance the requirements.':''}</p>}
      <div className="command-bar"><button hidden={visibleStep==='confirm'} aria-busy={busy} disabled={busy||!evidence.length} onClick={()=>void prepare()}>{busy&&<span className="processing-spinner" aria-hidden="true"/>}{stale?'Review updated requirements':'Review my requirements'}</button>{summary&&!stale&&interpretation?.state==='READY_FOR_CONFIRMATION'&&!acceptance.confirmed_contract&&<button hidden={visibleStep==='understanding'} disabled={busy} onClick={()=>void confirm()}>Confirm requirements</button>}{summary&&!stale&&!acceptance.confirmed_contract&&<button hidden={visibleStep==='confirm'} className="subtle" disabled={busy||!canRefine} onClick={()=>void refine()}>Clarify / Enhance Requirements</button>}</div>
      {acceptance.confirmed_contract?.current&&<div className="confirmed-state" role="status"><strong>Your report requirements are confirmed</strong><p>Confirmed <TenantTime value={acceptance.confirmed_contract.accepted_at}/>. If the request or supporting information changes, you will need to confirm the revised meaning.</p></div>}
    </section>
    {!businessInformationOnly&&<DurableGeneration visibleStep={visibleStep==='report'?'report':visibleStep?'build':undefined} hidden={Boolean(visibleStep&&!['build','report'].includes(visibleStep))} caseId={record.id} contract={acceptance.confirmed_contract} csrfToken={csrfToken} actorRole={actorRole} onReportReady={ready=>{setReportReady(ready);onReportReady?.(ready)}} onError={onError}/>}
  </section>;
}
