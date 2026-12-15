# azure is a stub standalone (constructing raises
# NotImplementedError); under CPython with the real packages
# construction succeeds.  Both print the same line; the
# native run exercises the stub path.
from azure.identity import DefaultAzureCredential
from azure.core.credentials import AzureKeyCredential
import azure.ai.documentintelligence as di

print("imported", DefaultAzureCredential is not None,
      AzureKeyCredential is not None, di is not None)
try:
    DefaultAzureCredential()
    print("constructed or stub")
except NotImplementedError:
    print("constructed or stub")
