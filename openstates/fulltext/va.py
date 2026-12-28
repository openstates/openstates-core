from lxml import html  # type: ignore

from .common import (
    extract_from_p_tags_html,
    extractor_for_element_by_id,
    Metadata,
)

# Virginia's pre-2025 bill pages (legp604.exe) wrap the bill in <div id="mainC">.
# Since the LIS relaunch the HTML versions on lis.blob.core.windows.net are bare
# fragments of <p> elements: no <html>, no <div id="mainC">, and no charset
# declaration in the markup (only in the HTTP header).


def handle_virginia_html(data: bytes, metadata: Metadata) -> str:
    if html.fromstring(data).findall(".//div[@id='mainC']"):
        return extractor_for_element_by_id("mainC")(data, metadata)
    # The files are UTF-8. Without a hint lxml guesses Latin-1 and turns "§" into "Â§".
    return extract_from_p_tags_html(b'<meta charset="utf-8">' + data, metadata)
