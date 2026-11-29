#!/usr/bin/env bash
# Deploy de Cortex a Cloud Run en el proyecto del hub de conocimiento, detrás de IAP
# (login con cuenta Google del dominio procontacto.com.mx).
#
# Requisitos previos (una sola vez, con cuenta OWNER de procontacto-agents-knowledge):
#   gcloud auth login
# Correr desde brain-visualizer/:  bash deploy_cortex.sh
set -euo pipefail

HUB=procontacto-agents-knowledge
QA=procontacto-claude
IMPL=procontacto-agents-implementer
DEP=procontacto-agents-deployment
REGION=us-central1
SVC=cortex
DOMAIN=procontacto.com.mx
SA=cortex-web@${HUB}.iam.gserviceaccount.com

echo "== 1. APIs =="
gcloud services enable run.googleapis.com cloudbuild.googleapis.com \
  artifactregistry.googleapis.com iap.googleapis.com \
  secretmanager.googleapis.com bigquery.googleapis.com \
  cloudresourcemanager.googleapis.com --project "$HUB"   # resourcemanager: lo pide el paso 5 (iap web add-iam-policy-binding)

echo "== 2. Service account de runtime =="
gcloud iam service-accounts create cortex-web --project "$HUB" \
  --display-name "Cortex (brain-visualizer) Cloud Run" 2>/dev/null || echo "  ya existe"

echo "== 3. Permisos =="
# Hub: lee agent_knowledge_graph / agent_skills / config_canales / agent_conversations
gcloud projects add-iam-policy-binding "$HUB" --member "serviceAccount:$SA" \
  --role roles/bigquery.dataViewer --condition=None -q >/dev/null
gcloud projects add-iam-policy-binding "$HUB" --member "serviceAccount:$SA" \
  --role roles/bigquery.jobUser --condition=None -q >/dev/null
# QA: run_costs (tabla propia del QA, NO migrada) + secret DeepSeek
gcloud projects add-iam-policy-binding "$QA" --member "serviceAccount:$SA" \
  --role roles/bigquery.dataViewer --condition=None -q >/dev/null
gcloud projects add-iam-policy-binding "$QA" --member "serviceAccount:$SA" \
  --role roles/bigquery.jobUser --condition=None -q >/dev/null
gcloud secrets add-iam-policy-binding DEEPSEEK_API_KEY --project "$QA" \
  --member "serviceAccount:$SA" --role roles/secretmanager.secretAccessor -q >/dev/null || true
# Implementer: panel "Agentes" (impl_agent.implementations) + su secret
# OJO: los 3 `secrets add-iam-policy-binding` de abajo necesitan OWNER en cada proyecto.
# Con rol editor dan 403 (secretmanager.secrets.setIamPolicy) -> el panel muestra "sin key".
gcloud projects add-iam-policy-binding "$IMPL" --member "serviceAccount:$SA" \
  --role roles/bigquery.dataViewer --condition=None -q >/dev/null || true
gcloud projects add-iam-policy-binding "$IMPL" --member "serviceAccount:$SA" \
  --role roles/bigquery.jobUser --condition=None -q >/dev/null || true
gcloud secrets add-iam-policy-binding DEEPSEEK_API_KEY --project "$IMPL" \
  --member "serviceAccount:$SA" --role roles/secretmanager.secretAccessor -q >/dev/null || true
gcloud secrets add-iam-policy-binding DEEPSEEK_API_KEY --project "$DEP" \
  --member "serviceAccount:$SA" --role roles/secretmanager.secretAccessor -q >/dev/null || true

echo "== 4. Deploy (privado + IAP) =="
gcloud beta run deploy "$SVC" --source . --project "$HUB" --region "$REGION" \
  --service-account "$SA" \
  --no-allow-unauthenticated --iap \
  --memory 512Mi --cpu 1 --min-instances 0 --max-instances 2 --timeout 120 \
  --set-env-vars "KNOWLEDGE_PROJECT=${HUB},KNOWLEDGE_DATASET=knowledge"

echo "== 5. IAP: invoker para el service agent + acceso al dominio =="
PNUM=$(gcloud projects describe "$HUB" --format='value(projectNumber)')
gcloud run services add-iam-policy-binding "$SVC" --project "$HUB" --region "$REGION" \
  --member "serviceAccount:service-${PNUM}@gcp-sa-iap.iam.gserviceaccount.com" \
  --role roles/run.invoker -q >/dev/null
gcloud beta iap web add-iam-policy-binding --project "$HUB" \
  --resource-type=cloud-run --service="$SVC" --region="$REGION" \
  --member "domain:${DOMAIN}" --role roles/iap.httpsResourceAccessor -q

echo
echo "URL:"
gcloud run services describe "$SVC" --project "$HUB" --region "$REGION" --format='value(status.url)'
