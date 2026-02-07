"""
Unit Tests for Citation Extractor

Tests citation detection from legal text including single citations,
multiple citations, ranges, and complex patterns.
"""

import pytest
from backend.app.legal_processing.citation_extractor import CitationExtractor, extract_citations


class TestCitationExtractor:
    """Test cases for CitationExtractor class."""
    
    def test_single_citation(self):
        """Test extraction of single section citation."""
        text = "This offense is defined in Section 24 of the Act."
        result = CitationExtractor.extract_citations(text)
        assert result == ["24"]
    
    def test_multiple_citations(self):
        """Test extraction of multiple section citations."""
        text = "As per Section 24 or Section 105, the punishment shall be..."
        result = CitationExtractor.extract_citations(text)
        assert set(result) == {"24", "105"}
    
    def test_section_range(self):
        """Test extraction of section ranges."""
        text = "Sections 10 to 15 shall apply to this case."
        result = CitationExtractor.extract_citations(text)
        expected = ["10", "11", "12", "13", "14", "15"]
        assert result == expected
    
    def test_section_range_hyphen(self):
        """Test extraction of section ranges with hyphen."""
        text = "Sections 20-22 are applicable."
        result = CitationExtractor.extract_citations(text)
        expected = ["20", "21", "22"]
        assert result == expected
    
    def test_subsection_reference(self):
        """Test extraction from sub-section references."""
        text = "As per sub-section (2) of section 45, the following applies..."
        result = CitationExtractor.extract_citations(text)
        assert "45" in result
    
    def test_complex_citation(self):
        """Test complex citation patterns."""
        text = """
        Under section 89, if the accused commits an offense as defined in Section 100,
        and violates sections 120 to 125, then as per section 200, punishment shall be awarded.
        """
        result = CitationExtractor.extract_citations(text)
        expected = {"89", "100", "120", "121", "122", "123", "124", "125", "200"}
        assert set(result) == expected
    
    def test_case_insensitive(self):
        """Test case-insensitive citation detection."""
        text = "section 50 and SECTION 60 and Section 70"
        result = CitationExtractor.extract_citations(text)
        assert set(result) == {"50", "60", "70"}
    
    def test_no_citations(self):
        """Test text with no citations."""
        text = "This is a general legal text without any specific section references."
        result = CitationExtractor.extract_citations(text)
        assert result == []
    
    def test_duplicate_citations(self):
        """Test deduplication of citations."""
        text = "Section 24 applies here. As mentioned in Section 24 earlier, Section 24 is important."
        result = CitationExtractor.extract_citations(text)
        assert result == ["24"]
    
    def test_as_per_pattern(self):
        """Test 'as per section X' pattern."""
        text = "As per section 67, the following rules apply."
        result = CitationExtractor.extract_citations(text)
        assert result == ["67"]
    
    def test_under_pattern(self):
        """Test 'under section X' pattern."""
        text = "Under section 89, this is prohibited."
        result = CitationExtractor.extract_citations(text)
        assert result == ["89"]
    
    def test_in_section_pattern(self):
        """Test 'in section X' pattern."""
        text = "As defined in section 123, the term means..."
        result = CitationExtractor.extract_citations(text)
        assert result == ["123"]
    
    def test_normalize_citations(self):
        """Test citation normalization."""
        citations = ["100", "24", "50", "24", "100"]
        result = CitationExtractor.normalize_citations(citations)
        assert result == ["24", "50", "100"]
    
    def test_section_range_sanity_check(self):
        """Test that huge ranges are not expanded."""
        text = "Sections 1 to 500 apply."
        result = CitationExtractor.extract_citations(text)
        # Should not expand huge range
        assert len(result) <= 100
    
    def test_convenience_function(self):
        """Test convenience function."""
        text = "Section 42 is the answer."
        result = extract_citations(text)
        assert result == ["42"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
