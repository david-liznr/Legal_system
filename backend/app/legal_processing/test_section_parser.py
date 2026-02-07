"""
Unit Tests for Section Parser

Tests section parsing including subsections, illustrations, explanations,
and content cleaning.
"""

import pytest
from bs4 import BeautifulSoup
from backend.app.legal_processing.section_parser import SectionParser


class TestSectionParser:
    """Test cases for SectionParser class."""
    
    @pytest.fixture
    def parser(self):
        """Create a SectionParser instance."""
        return SectionParser()
    
    def test_extract_section_number_from_heading(self, parser):
        """Test section number extraction from heading."""
        html = """
        <html>
            <h1>Section 42 - The Answer</h1>
            <p>Content here</p>
        </html>
        """
        soup = BeautifulSoup(html, 'html.parser')
        result = parser.extract_section_number(soup)
        assert result == "42"
    
    def test_extract_section_title(self, parser):
        """Test section title extraction."""
        html = """
        <html>
            <h2>Section 100 - Punishment for Murder</h2>
            <p>Content here</p>
        </html>
        """
        soup = BeautifulSoup(html, 'html.parser')
        result = parser.extract_section_title(soup)
        assert "Punishment for Murder" in result
    
    def test_parse_subsections_numbered(self, parser):
        """Test parsing of numbered subsections."""
        content = """
        (1) First subsection text here.
        (2) Second subsection text here.
        (3) Third subsection text here.
        """
        result = parser.parse_subsections(content)
        assert "(1)" in result
        assert "(2)" in result
        assert "(3)" in result
        assert "First subsection" in result["(1)"]
    
    def test_parse_subsections_lettered(self, parser):
        """Test parsing of lettered subsections."""
        content = """
        (a) First lettered subsection.
        (b) Second lettered subsection.
        (c) Third lettered subsection.
        """
        result = parser.parse_subsections(content)
        assert "(a)" in result
        assert "(b)" in result
        assert "(c)" in result
    
    def test_parse_subsections_mixed(self, parser):
        """Test parsing of mixed numbered and lettered subsections."""
        content = """
        (1) First numbered subsection.
        (a) First lettered under (1).
        (b) Second lettered under (1).
        (2) Second numbered subsection.
        """
        result = parser.parse_subsections(content)
        assert "(1)" in result
        assert "(2)" in result
        assert "(a)" in result
        assert "(b)" in result
    
    def test_extract_illustrations(self, parser):
        """Test extraction of illustrations."""
        html = """
        <html>
            <p>Section content here.</p>
            <div class="illustration">
                <strong>Illustration:</strong>
                A kills B. A is guilty of murder.
            </div>
        </html>
        """
        soup = BeautifulSoup(html, 'html.parser')
        content = soup.get_text()
        result = parser.extract_illustrations(soup, content)
        assert len(result) > 0
    
    def test_extract_explanations(self, parser):
        """Test extraction of explanations."""
        html = """
        <html>
            <p>Section content here.</p>
            <div class="explanation">
                <strong>Explanation:</strong>
                For the purposes of this section, "murder" means...
            </div>
        </html>
        """
        soup = BeautifulSoup(html, 'html.parser')
        content = soup.get_text()
        result = parser.extract_explanations(soup, content)
        assert len(result) > 0
    
    def test_clean_content(self, parser):
        """Test content cleaning."""
        text = """
        Print Page
        Download PDF
        
        This is the actual legal content.
        
        Share this
        Copyright 2023
        """
        result = parser.clean_content(text)
        assert "Print Page" not in result
        assert "Download PDF" not in result
        assert "actual legal content" in result
    
    def test_parse_section_complete(self, parser):
        """Test complete section parsing."""
        html = """
        <html>
            <header>Navigation</header>
            <div class="content">
                <h1>Section 100 - Punishment for Murder</h1>
                <p>Whoever commits murder shall be punished with:</p>
                <p>(1) Death, or</p>
                <p>(2) Imprisonment for life</p>
                <p>Explanation: Murder is the unlawful killing of a human being.</p>
            </div>
            <footer>Copyright</footer>
        </html>
        """
        soup = BeautifulSoup(html, 'html.parser')
        result = parser.parse_section(soup, "http://example.com/section/100")
        
        assert result["section_number"] == "100"
        assert "Punishment for Murder" in result["title"]
        assert len(result["content"]) > 0
        assert result["source_url"] == "http://example.com/section/100"
    
    def test_extract_section_number_with_class(self, parser):
        """Test section number extraction from element with class."""
        html = """
        <html>
            <div class="section-number">Section 42</div>
            <p>Content here</p>
        </html>
        """
        soup = BeautifulSoup(html, 'html.parser')
        result = parser.extract_section_number(soup)
        assert result == "42"
    
    def test_extract_section_number_fallback(self, parser):
        """Test section number extraction fallback."""
        html = """
        <html>
            <p>This is Section 99 of the Act.</p>
        </html>
        """
        soup = BeautifulSoup(html, 'html.parser')
        result = parser.extract_section_number(soup)
        assert result == "99"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
