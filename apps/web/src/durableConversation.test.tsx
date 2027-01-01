import {expect,it} from 'vitest';
import {renderToStaticMarkup} from 'react-dom/server';
import {DurableConversation,fileSelection,readableCsv} from './durableConversation';
import type {CaseRecord} from './api';

const record:CaseRecord={id:'case-1',company_id:'company-1',creator_membership_id:'member-1',current_request_version_id:'request-1',version:1,semantic_context_version:3,created_at:'2026-09-24T00:00:00Z',updated_at:'2026-09-24T00:00:00Z',current_request:{id:'request-1',sequence:1,request_text:'Compare capacity by facility.',created_at:'2026-09-24T00:00:00Z'}};

it('labels durable messages and qualified evidence without claiming generated output',()=>{
  const html=renderToStaticMarkup(<DurableConversation record={record} csrfToken="csrf" onContextChanged={()=>{}} onError={()=>{}}/>);
  expect(html).toContain('Your report journey');
  expect(html).toContain('Shape your report');
  expect(html).toContain('Add more requirements');
  expect(html).toContain('Data and reference material');
  expect(html).toContain('Confirmation requires a qualified data source');
  expect(html).toContain('Review the understanding');
  for(const step of ['Goal','Information','Understanding','Confirm','Build','Report'])expect(html).toContain(`<strong>${step}</strong>`);
  expect(html).toContain('aria-current="step"');
  expect(html).not.toMatch(/candidate ready|report generated/i);
});

const limits={data_extensions:['CSV','XLSX'],reference_extensions:['PNG'],max_file_bytes:32,max_files_per_selection:4,max_answer_characters:200};
it('uses the tenant CSV subset while retaining workbook and reference routes',()=>{
 const files=['table.CSV','sheet.xlsx','diagram.png','csv'].map(name=>new File(['data'],name));
 expect(files.map(file=>!fileSelection(file,limits,true,true).error)).toEqual([true,false,false,false]);
 expect(fileSelection(files[1],limits,false,true)).toEqual({kind:'DATA_SOURCE',error:undefined});
 expect(fileSelection(files[2],limits,false,false).kind).toBe('REFERENCE_MATERIAL');
 expect(fileSelection(files[0],{...limits,data_extensions:['XLSX']},true,true).error).toBeTruthy();
 expect(fileSelection(files[0],{...limits,max_file_bytes:1},true,true).error).toBeTruthy();
});
it('explains UTF-8 CSV and omits workbook choices on the tenant workflow',()=>{
 const html=renderToStaticMarkup(<DurableConversation record={record} csrfToken="csrf" tenantCsvOnly businessInformationOnly onContextChanged={()=>{}} onError={()=>{}}/>);
 expect(html).toContain('UTF-8 CSV');
 expect(html).toContain('accept=".csv"');
 expect(html).not.toMatch(/XLSX|Supporting information is optional/);
});
it('checks actual CSV encoding without altering uploaded bytes',async()=>{
 const file=new File(['\ufeffCity,Count\r\nZürich,1\r\n'],'data.csv');
 const before=await file.arrayBuffer();
 expect(await readableCsv(file)).toBe(true);
 expect(await file.arrayBuffer()).toEqual(before);
 for(const bytes of [[],[0xff,0xfe],[65,0,66]]){
   expect(await readableCsv(new File([new Uint8Array(bytes)],'data.csv'))).toBe(false);
 }
});
