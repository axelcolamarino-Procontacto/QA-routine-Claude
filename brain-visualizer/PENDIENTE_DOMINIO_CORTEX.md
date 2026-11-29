# Dominio pendiente: `cortex.procontacto.com.mx`

## Estado actual

- El servicio publicado se llama `cortex` y vive en el proyecto de Google Cloud `procontacto-agents-knowledge`, región `us-central1`.
- La versión web ya está desplegada y funciona con su URL actual de Cloud Run.
- El servidor local de prueba fue detenido.
- El dominio todavía **no** está verificado, por lo que el mapeo personalizado no puede crearse aún.

## Paso pendiente: DNS

La zona DNS que administra `procontacto.com.mx` no está en los proyectos de agentes visibles. No crear una zona nueva ni agregar el registro en `procontacto-agents-knowledge`, `procontacto-claude` o `procontacto-agents-implementer`.

Pedir acceso al proyecto de Google Cloud que contiene la zona Cloud DNS `procontacto.com.mx`. Dentro de esa zona, crear este registro:

| Campo | Valor |
| --- | --- |
| Nombre / host | `cortex` |
| Tipo | `TXT` |
| TTL | `300` |
| Datos | `google-site-verification=QYiZ7DhhkubQhmR5X-fIQFcYvetqt8vVr3hhG4_eyZ8` |

Si el proveedor solicita el nombre completo, usar `cortex.procontacto.com.mx.`.

## Después de guardar el TXT

1. Esperar unos minutos a que el registro se propague.
2. En Google Search Console, verificar la propiedad `cortex.procontacto.com.mx` con la cuenta corporativa que administrará el dominio.
3. Crear el mapeo de Cloud Run:

```powershell
gcloud beta run domain-mappings create `
  --service cortex `
  --domain cortex.procontacto.com.mx `
  --region us-central1 `
  --project procontacto-agents-knowledge
```

4. Consultar el mapeo creado y agregar los registros que Google indique para el enrutamiento y certificado HTTPS:

```powershell
gcloud beta run domain-mappings describe cortex.procontacto.com.mx `
  --region us-central1 `
  --project procontacto-agents-knowledge
```

5. Esperar a que el certificado quede activo y comprobar:

```text
https://cortex.procontacto.com.mx
```
