import unittest
from bs4 import BeautifulSoup
from strategies.base import pick_pdf_from_html


class TestIEEEPickers(unittest.TestCase):
    def test_ieee_meta_tag(self):
        page_url = "https://ieeexplore.ieee.org/document/8826541"
        html = '<html><head><meta name="citation_pdf_url" content="/stamp/stamp.jsp?tp=&arnumber=8826541"></head><body></body></html>'
        url = pick_pdf_from_html(page_url, html)
        self.assertEqual(
            url,
            "https://ieeexplore.ieee.org/stamp/stamp.jsp?tp=&arnumber=8826541",
        )

    def test_ieee_pdf_button(self):
        page_url = "https://ieeexplore.ieee.org/document/8826541"
        html = '<html><body><a href="/stamp/stamp.jsp?tp=&arnumber=8826541">PDF</a></body></html>'
        url = pick_pdf_from_html(page_url, html)
        self.assertEqual(
            url,
            "https://ieeexplore.ieee.org/stamp/stamp.jsp?tp=&arnumber=8826541",
        )

    def test_ieee_fallback(self):
        page_url = "https://ieeexplore.ieee.org/document/8826541"
        html = "<html><body>No pdf hints here</body></html>"
        url = pick_pdf_from_html(page_url, html)
        self.assertEqual(
            url,
            "https://ieeexplore.ieee.org/stampPDF/getPDF.jsp?tp=&arnumber=8826541",
        )


if __name__ == "__main__":
    unittest.main()

