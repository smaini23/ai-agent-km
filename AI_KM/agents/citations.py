"""
Citations Agent

Formats citations with file titles and page/slide references.
Handles various document types and citation styles.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import logging
import re
from urllib.parse import urlparse
import os


class CitationStyle(Enum):
    """Supported citation styles"""
    ENTERPRISE = "enterprise"  # [Title – location]
    APA = "apa"
    MLA = "mla"
    CHICAGO = "chicago"
    IEEE = "ieee"


@dataclass
class CitationEntry:
    """Individual citation entry"""
    title: str
    authors: List[str]
    source_path: str
    page_number: Optional[str] = None
    section: Optional[str] = None
    date_created: Optional[str] = None
    date_accessed: Optional[str] = None
    url: Optional[str] = None
    document_type: Optional[str] = None
    version: Optional[str] = None


class Citations:
    """
    Citation formatting service for enterprise documents
    """
    
    def __init__(self, default_style: CitationStyle = CitationStyle.ENTERPRISE):
        self.logger = logging.getLogger(__name__)
        self.default_style = default_style
        
        # Document type mappings
        self.doc_type_extensions = {
            '.pdf': 'PDF Document',
            '.docx': 'Word Document',
            '.doc': 'Word Document',
            '.pptx': 'PowerPoint Presentation',
            '.ppt': 'PowerPoint Presentation',
            '.xlsx': 'Excel Spreadsheet',
            '.xls': 'Excel Spreadsheet',
            '.txt': 'Text Document',
            '.md': 'Markdown Document',
            '.html': 'Web Page',
            '.htm': 'Web Page'
        }
        
        # Repository type mappings
        self.repo_types = {
            '/sharepoint/': 'SharePoint',
            '/policies/': 'Policy Document',
            '/procedures/': 'Procedure Manual',
            '/sop/': 'Standard Operating Procedure',
            '/guidelines/': 'Guidelines',
            '/manuals/': 'Manual',
            '/wiki/': 'Wiki Page',
            '/docs/': 'Documentation'
        }
    
    def create_citations(self, passages: List[Dict[str, Any]], 
                        style: Optional[CitationStyle] = None) -> List[str]:
        """
        Create formatted citations from passages
        
        Args:
            passages: List of passage dictionaries with metadata
            style: Citation style to use (defaults to instance default)
        
        Returns:
            List of formatted citation strings
        """
        
        style = style or self.default_style
        citations = []
        seen_sources = set()
        
        for passage in passages:
            # Create citation entry
            entry = self._create_citation_entry(passage)
            
            # Avoid duplicate citations
            source_key = f"{entry.title}:{entry.source_path}"
            if source_key in seen_sources:
                continue
            seen_sources.add(source_key)
            
            # Format citation based on style
            formatted_citation = self._format_citation(entry, style)
            if formatted_citation:
                citations.append(formatted_citation)
        
        self.logger.info(f"Created {len(citations)} citations in {style.value} style")
        return citations
    
    def _create_citation_entry(self, passage: Dict[str, Any]) -> CitationEntry:
        """Create citation entry from passage metadata"""
        
        # Extract basic information
        source_path = passage.get('source', passage.get('path', ''))
        title = passage.get('title', self._extract_title_from_path(source_path))
        
        # Extract authors (if available)
        authors = []
        if 'author' in passage:
            author_text = passage['author']
            if isinstance(author_text, str):
                authors = [author_text]
            elif isinstance(author_text, list):
                authors = author_text
        
        # Extract location information
        page_number = passage.get('page')
        section = passage.get('section')
        
        # If no specific location, try to extract from chunk metadata
        if not page_number and not section:
            chunk_id = passage.get('chunk_id', '')
            if 'page' in chunk_id:
                page_match = re.search(r'page[_-]?(\d+)', chunk_id, re.IGNORECASE)
                if page_match:
                    page_number = page_match.group(1)
            elif 'section' in chunk_id:
                section_match = re.search(r'section[_-]?([^_-]+)', chunk_id, re.IGNORECASE)
                if section_match:
                    section = section_match.group(1)
        
        # Extract document type from extension
        doc_type = self._get_document_type(source_path)
        
        # Create citation entry
        return CitationEntry(
            title=title,
            authors=authors,
            source_path=source_path,
            page_number=page_number,
            section=section,
            date_created=passage.get('created_date'),
            date_accessed=passage.get('accessed_date'),
            url=passage.get('url'),
            document_type=doc_type,
            version=passage.get('version')
        )
    
    def _extract_title_from_path(self, source_path: str) -> str:
        """Extract meaningful title from file path"""
        
        if not source_path:
            return "Unknown Document"
        
        # Get filename without extension
        filename = os.path.splitext(os.path.basename(source_path))[0]
        
        # Clean up filename
        title = filename.replace('_', ' ').replace('-', ' ').title()
        
        # Add context from path if meaningful
        path_parts = source_path.split('/')
        if len(path_parts) > 2:
            parent_dir = path_parts[-2].replace('_', ' ').replace('-', ' ').title()
            if parent_dir not in ['Docs', 'Documents', 'Files']:
                title = f"{parent_dir} - {title}"
        
        return title
    
    def _get_document_type(self, source_path: str) -> str:
        """Determine document type from path"""
        
        if not source_path:
            return "Document"
        
        # Check repository type first
        for path_pattern, repo_type in self.repo_types.items():
            if path_pattern in source_path.lower():
                return repo_type
        
        # Check file extension
        _, ext = os.path.splitext(source_path.lower())
        return self.doc_type_extensions.get(ext, "Document")
    
    def _format_citation(self, entry: CitationEntry, style: CitationStyle) -> str:
        """Format citation according to specified style"""
        
        if style == CitationStyle.ENTERPRISE:
            return self._format_enterprise_citation(entry)
        elif style == CitationStyle.APA:
            return self._format_apa_citation(entry)
        elif style == CitationStyle.MLA:
            return self._format_mla_citation(entry)
        elif style == CitationStyle.CHICAGO:
            return self._format_chicago_citation(entry)
        elif style == CitationStyle.IEEE:
            return self._format_ieee_citation(entry)
        else:
            return self._format_enterprise_citation(entry)
    
    def _format_enterprise_citation(self, entry: CitationEntry) -> str:
        """Format citation in enterprise style: [Title – location]"""
        
        # Build location string
        location_parts = []
        
        if entry.page_number:
            location_parts.append(f"page {entry.page_number}")
        elif entry.section:
            location_parts.append(f"section {entry.section}")
        else:
            location_parts.append("content")
        
        # Add document type if not obvious from title
        if entry.document_type and entry.document_type not in entry.title:
            location_parts.append(entry.document_type)
        
        location = ", ".join(location_parts)
        
        return f"[{entry.title} – {location}]"
    
    def _format_apa_citation(self, entry: CitationEntry) -> str:
        """Format citation in APA style"""
        
        parts = []
        
        # Authors
        if entry.authors:
            if len(entry.authors) == 1:
                parts.append(f"{entry.authors[0]}")
            elif len(entry.authors) == 2:
                parts.append(f"{entry.authors[0]} & {entry.authors[1]}")
            else:
                parts.append(f"{entry.authors[0]} et al.")
        
        # Date
        if entry.date_created:
            parts.append(f"({entry.date_created[:4]})")
        
        # Title
        parts.append(f"{entry.title}")
        
        # Location
        if entry.page_number:
            parts.append(f"(p. {entry.page_number})")
        
        return ". ".join(parts) + "."
    
    def _format_mla_citation(self, entry: CitationEntry) -> str:
        """Format citation in MLA style"""
        
        parts = []
        
        # Authors (Last, First)
        if entry.authors:
            author = entry.authors[0]
            if ',' in author:
                parts.append(author)
            else:
                name_parts = author.split()
                if len(name_parts) >= 2:
                    parts.append(f"{name_parts[-1]}, {' '.join(name_parts[:-1])}")
                else:
                    parts.append(author)
        
        # Title
        parts.append(f'"{entry.title}"')
        
        # Date
        if entry.date_created:
            parts.append(entry.date_created)
        
        # Page
        if entry.page_number:
            parts.append(f"p. {entry.page_number}")
        
        return ", ".join(parts) + "."
    
    def _format_chicago_citation(self, entry: CitationEntry) -> str:
        """Format citation in Chicago style"""
        
        parts = []
        
        # Authors
        if entry.authors:
            parts.append(entry.authors[0])
        
        # Title
        parts.append(f'"{entry.title}"')
        
        # Document type
        if entry.document_type:
            parts.append(entry.document_type)
        
        # Date
        if entry.date_created:
            parts.append(entry.date_created)
        
        # Page
        if entry.page_number:
            parts.append(entry.page_number)
        
        return ", ".join(parts) + "."
    
    def _format_ieee_citation(self, entry: CitationEntry) -> str:
        """Format citation in IEEE style"""
        
        parts = []
        
        # Authors
        if entry.authors:
            if len(entry.authors) == 1:
                parts.append(f"{entry.authors[0]},")
            else:
                parts.append(f"{entry.authors[0]} et al.,")
        
        # Title
        parts.append(f'"{entry.title},"')
        
        # Document type
        if entry.document_type:
            parts.append(f"{entry.document_type},")
        
        # Date
        if entry.date_created:
            parts.append(f"{entry.date_created}.")
        
        # Page
        if entry.page_number:
            parts.append(f"p. {entry.page_number}.")
        
        return " ".join(parts)
    
    def create_inline_citations(self, text: str, passages: List[Dict[str, Any]], 
                               style: Optional[CitationStyle] = None) -> str:
        """
        Add inline citations to text
        
        Args:
            text: Text to add citations to
            passages: Source passages with metadata
            style: Citation style to use
        
        Returns:
            Text with inline citations added
        """
        
        style = style or self.default_style
        
        # Create citation entries
        citation_entries = []
        for i, passage in enumerate(passages):
            entry = self._create_citation_entry(passage)
            citation_entries.append((i + 1, entry))
        
        # For enterprise style, we add inline brackets
        if style == CitationStyle.ENTERPRISE:
            # Add citations at the end of sentences that reference source content
            cited_text = text
            
            for i, (num, entry) in enumerate(citation_entries):
                # Simple approach: add citation to sentences that contain key terms from the passage
                content = passages[i].get('content', '').lower()
                content_words = set(content.split())
                
                sentences = text.split('.')
                for j, sentence in enumerate(sentences):
                    sentence_words = set(sentence.lower().split())
                    overlap = len(sentence_words.intersection(content_words))
                    
                    # If significant overlap, add citation
                    if overlap >= 3 and f"[{entry.title}" not in sentence:
                        location = "content"
                        if entry.page_number:
                            location = f"page {entry.page_number}"
                        elif entry.section:
                            location = f"section {entry.section}"
                        
                        citation = f" [{entry.title} – {location}]"
                        sentences[j] = sentence + citation
                
                cited_text = '.'.join(sentences)
            
            return cited_text
        
        else:
            # For academic styles, use numbered citations
            cited_text = text
            for i, (num, entry) in enumerate(citation_entries):
                cited_text += f" [{num}]"
            
            return cited_text
    
    def create_bibliography(self, passages: List[Dict[str, Any]], 
                           style: Optional[CitationStyle] = None) -> List[str]:
        """
        Create a bibliography/reference list
        
        Args:
            passages: Source passages with metadata
            style: Citation style to use
        
        Returns:
            List of formatted bibliography entries
        """
        
        style = style or self.default_style
        
        # Create citation entries
        entries = []
        seen_sources = set()
        
        for passage in passages:
            entry = self._create_citation_entry(passage)
            source_key = f"{entry.title}:{entry.source_path}"
            
            if source_key not in seen_sources:
                seen_sources.add(source_key)
                entries.append(entry)
        
        # Format bibliography entries
        bibliography = []
        for i, entry in enumerate(entries, 1):
            if style == CitationStyle.ENTERPRISE:
                # Simple format for enterprise
                bib_entry = f"{i}. {entry.title}"
                if entry.authors:
                    bib_entry += f" by {', '.join(entry.authors)}"
                if entry.date_created:
                    bib_entry += f" ({entry.date_created})"
                bibliography.append(bib_entry)
            else:
                # Use full citation format
                formatted = self._format_citation(entry, style)
                bibliography.append(f"{i}. {formatted}")
        
        return bibliography
    
    def validate_citations(self, citations: List[str]) -> Dict[str, Any]:
        """Validate citation format and completeness"""
        
        validation_result = {
            'valid_citations': 0,
            'invalid_citations': 0,
            'missing_elements': [],
            'format_issues': []
        }
        
        for citation in citations:
            is_valid = True
            
            # Check for basic structure
            if not ('[' in citation and ']' in citation):
                validation_result['invalid_citations'] += 1
                validation_result['format_issues'].append("Missing citation brackets")
                continue
                
            # Check for required separator
            if ' – ' not in citation:
                is_valid = False
                validation_result['format_issues'].append("Missing location separator (–)")
            
            # Extract title and location
            match = re.match(r'\[([^–]*?)(?:\s*–\s*([^\]]+))?\]', citation)
            if match:
                title, location = match.groups()
                if not title or not title.strip():
                    is_valid = False
                    validation_result['missing_elements'].append("Empty title")
                if not location or not location.strip():
                    is_valid = False
                    validation_result['missing_elements'].append("Empty location")
            else:
                is_valid = False
                validation_result['format_issues'].append("Invalid citation format")
            
            if is_valid:
                validation_result['valid_citations'] += 1
            else:
                validation_result['invalid_citations'] += 1
        
        return validation_result


# Example usage
def example_usage():
    """Example of how to use the Citations service"""
    citations_service = Citations()
    
    # Mock passages
    passages = [
        {
            'title': 'Employee Handbook',
            'author': 'HR Department',
            'source': '/policies/hr/handbook.pdf',
            'page': '15',
            'created_date': '2024-01-15',
            'content': 'Vacation policy information...'
        },
        {
            'title': 'Standard Operating Procedures',
            'author': 'Operations Team',
            'source': '/sop/operations.docx',
            'section': '3.2',
            'version': 'v2.1',
            'content': 'Process documentation...'
        }
    ]
    
    # Create citations
    enterprise_citations = citations_service.create_citations(passages, CitationStyle.ENTERPRISE)
    print("Enterprise citations:")
    for citation in enterprise_citations:
        print(f"  {citation}")
    
    # Create APA citations
    apa_citations = citations_service.create_citations(passages, CitationStyle.APA)
    print("\nAPA citations:")
    for citation in apa_citations:
        print(f"  {citation}")
    
    # Add inline citations to text
    text = "Employees are entitled to vacation leave. The process must be followed for approval."
    cited_text = citations_service.create_inline_citations(text, passages)
    print(f"\nText with citations:\n{cited_text}")
    
    # Create bibliography
    bibliography = citations_service.create_bibliography(passages)
    print("\nBibliography:")
    for entry in bibliography:
        print(f"  {entry}")


if __name__ == "__main__":
    example_usage()
