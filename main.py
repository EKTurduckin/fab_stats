from event_csv_upload import *
from event_html_download import *
from pairing_extract import *

upload_event_csv("event.csv") # Will break if attempting to upload a record that already exists

download_html_docs()

extract_post_record()