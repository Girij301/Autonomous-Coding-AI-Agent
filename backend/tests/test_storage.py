from app.services.storage_service import storage_service

key = "test/hello.txt"
storage_service.upload(key, b"Hello Backblaze!", content_type="text/plain")
print("Uploaded.")

data = storage_service.download(key)
print("Downloaded content:", data.decode())

url = storage_service.generate_presigned_url(key)
print("Presigned URL:", url)

storage_service.delete(key)
print("Deleted.")
