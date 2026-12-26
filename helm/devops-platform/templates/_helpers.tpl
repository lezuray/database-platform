{{/*
Helper templates — reusable snippets.
These generate consistent labels and names across all resources.
*/}}

{{- define "devops-platform.name" -}}
{{ .Values.app.name }}
{{- end }}

{{- define "devops-platform.labels" -}}
app.kubernetes.io/name: {{ .Values.app.name }}
app.kubernetes.io/version: {{ .Chart.AppVersion }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{- define "devops-platform.selectorLabels" -}}
app: {{ .Values.app.name }}
{{- end }}