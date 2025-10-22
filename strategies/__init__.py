# python
# file: 'strategies/__init__.py'
from .base import pick_pdf_from_html

# Side-effect imports to register strategies
from . import generic  # noqa: F401
from . import pmc      # noqa: F401
from . import pubmed   # noqa: F401
from . import nature   # noqa: F401
from . import arxiv    # noqa: F401
from . import ieee     # noqa: F401

__all__ = ["pick_pdf_from_html"]

