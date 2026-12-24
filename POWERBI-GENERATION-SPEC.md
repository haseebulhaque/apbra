# Editable Power BI report delivery

A successful generation returns a complete editable Power BI project that a user can save and open in Power BI Desktop. Foundry and its authorised tools author the report and compile the downloadable package. APBRA supplies the confirmed request, complete permitted conversation, authorised sources and delivery instructions.

## What Foundry creates

The project includes the Power BI project entry point, report definition and the semantic model needed for the requested report. The agent determines the relationships, calculations, visuals and layout from the user’s request and data. The package must preserve editability. A screenshot, PDF, narrative, design description or code pasted into chat cannot substitute for the requested project.

## What APBRA delivers

1. Recheck the acting user’s access and send the confirmed request through the organisation’s configured agent.
2. Match the response and file reference to the session and generation attempt. Retrieve the original through the authenticated connection immediately.
3. Save the exact bytes privately with the filename, size, content digest, responsible user, organisation, request, attempt and target version. Check current access at save.
4. Serve that same file from APBRA storage after checking access on every download. Keep earlier versions available for download and restore under the retention policy.

APBRA does not author, compile, repair, repackage or rewrite the project. A user can download the original, judge its accuracy and request a correction. The isolated MVP requires no additional writer attestation, external signature, quality score, reviewer approval or certification label before download.

## If something goes wrong

| Situation | User experience |
| --- | --- |
| The agent needs more information | Show the question in the conversation and let the user answer. |
| Foundry returned no file | Explain that no downloadable project arrived. Keep the request and let the user initiate a new attempt. |
| The reference expired or transfer failed | Show the retrieval failure. Keep prior downloads available and offer an appropriate recovery step. |
| The response belongs to another request, access was lost or the transfer is unsafe | Stop the affected operation and protect the other request’s information. Explain the available recovery path without exposing private details. |
| A downloaded report contains an error | Preserve it. Let the user describe the correction against that version. A successful change creates a new version. |

## First open and product testing

For a packaged project, extract the full folder, open the `.pbip` file in Power BI Desktop and select **Refresh** if the data needs loading. Keep the report and model folders together. Editing, saving and reopening the project tests editability. These checks belong to product acceptance and take place after download.

Publishing to Power BI, setting up gateway credentials and deploying a workspace are separate operations. Downloading a project grants none of those permissions.

[Generation contract](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/9404417) · [Browser and Desktop acceptance](MVP-ACCEPTANCE-CRITERIA.md)
