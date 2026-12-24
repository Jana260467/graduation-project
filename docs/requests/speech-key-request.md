# Request for the speech upload key (Week 2)

To: Jana Ahmed (Student 4, accounts) · copy: Ritaj Mohamed (Student 3, MinIO). Send now; needed by Monday 11 January.

> Hi Jana, for the recordings on 12–13 January I need the **speech-uploader** key for the MinIO bucket `speech-raw`
> (policy `platform/infra/base-services/policies/speech-uploader.json`, upload and read-back only, no delete, no other
> buckets). Please hand it over on site or through the secret folder, never in chat or Git. The upload tool reads it
> from `MINIO_ACCESS_KEY` / `MINIO_SECRET_KEY` (or the `*_FILE` secret files). Ritaj, please send the
> `MINIO_ENDPOINT` (host:port on the x86 server) and whether it is HTTPS. Thanks!

Check after receiving it (on site, with Ritaj):

```bash
python models/speech/check_recordings.py --input <recordings folder> --output <reports folder>
python models/speech/upload_minio.py --input <recordings folder> --report <reports folder>/recording-check.json --dry-run   # uploads nothing
```
