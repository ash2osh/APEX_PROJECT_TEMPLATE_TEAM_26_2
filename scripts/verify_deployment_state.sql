-- Called by export_apps.sql inside its before/after revision observations.
-- The generated deployment file separately supplies the nonpublic checksum salt.
SET VERIFY OFF
SET LONG 2000000000
SET LONGCHUNKSIZE 32767
SPOOL .apex-deployment-state.json
SELECT JSON_OBJECT(
  'subscription' VALUE JSON_OBJECT('masterApplicationIds' VALUE
    COALESCE((SELECT JSON_ARRAYAGG(master_application_id ORDER BY master_application_id RETURNING CLOB)
       FROM apex_subscribed_components WHERE application_id = &&app_id), TO_CLOB('[]')) FORMAT JSON RETURNING CLOB),
  'workspace' VALUE JSON_OBJECT('name' VALUE workspace),
  'app' VALUE JSON_OBJECT(
    'id' VALUE application_id,
    'name' VALUE application_name,
    'databaseSession' VALUE JSON_OBJECT('parsingSchema' VALUE owner),
    'runtime' VALUE JSON_OBJECT(
      'debugging' VALUE CASE debugging WHEN 'Allowed' THEN 'true' WHEN 'Not Allowed' THEN 'false' END FORMAT JSON,
      'logging' VALUE CASE logging WHEN 'Yes' THEN 'true' WHEN 'No' THEN 'false' END FORMAT JSON
    )
  )
  RETURNING CLOB
) FROM apex_applications WHERE application_id = &&app_id;
SPOOL OFF
