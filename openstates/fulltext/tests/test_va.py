from openstates.fulltext import get_extract_func
from openstates.fulltext.common import Metadata
from openstates.fulltext.va import handle_virginia_html

VA = "ocd-jurisdiction/country:us/state:va/government"
METADATA: Metadata = {
    "url": "https://lis.blob.core.windows.net/files/1089984.HTML",
    "media_type": "text/html",
    "title": "A BILL to amend and reenact",
    "jurisdiction_id": VA,
}

# Excerpt of the 2026 SB 416 introduced text as served after the LIS relaunch: a bare run of
# <p> elements, UTF-8, no <html>, no <div id="mainC">, no charset in the markup.
NEW_FORMAT = (
    "<br /><p style='text-align:center;'>2026 SESSION</p>"
    "<p style='text-align:right;'>INTRODUCED</p>"
    "<p class='billnumber' style='text-align:center;'>SENATE BILL NO. 416</p>"
    "<p class='ldtitle'>A BILL to amend and reenact § "
    "<a href='https://law.lis.virginia.gov/vacode/19.2-303.6/'>19.2-303.6</a> "
    "of the Code of Virginia, relating to deferred disposition in a criminal case.</p>"
    "<p>Be it enacted by the General Assembly of Virginia:</p>"
).encode()

# The older layout: the bill sits inside <div id="mainC"> on a full page.
OLD_FORMAT = (
    b"<html><head><title>LIS</title></head><body><div id='header'>Menu</div>"
    b"<div id='mainC'><p>A BILL to amend the Code of Virginia.</p></div>"
    b"<div id='footer'>Footer</div></body></html>"
)


def test_new_format_fragment_is_extracted():
    text = handle_virginia_html(NEW_FORMAT, METADATA)
    assert "SENATE BILL NO. 416" in text
    assert "deferred disposition in a criminal case" in text
    assert "Be it enacted by the General Assembly of Virginia:" in text


def test_new_format_keeps_the_section_sign():
    text = handle_virginia_html(NEW_FORMAT, METADATA)
    assert "§ 19.2-303.6" in text
    assert "Â" not in text  # UTF-8 read as Latin-1


def test_old_format_still_uses_the_main_div():
    text = handle_virginia_html(OLD_FORMAT, METADATA)
    assert text == "A BILL to amend the Code of Virginia."
    assert "Menu" not in text and "Footer" not in text


def test_an_empty_page_gives_empty_text():
    assert handle_virginia_html(b"<html><body></body></html>", METADATA) == ""


def test_virginia_html_is_routed_to_the_handler():
    func = get_extract_func(METADATA)
    assert func is handle_virginia_html
    assert "SENATE BILL NO. 416" in func(NEW_FORMAT, METADATA)
