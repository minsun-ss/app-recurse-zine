import pytest

from rccheckinzine.util.recurse import process_batch


class TestProcessBatch:
    """Tests for the process_batch function that extracts and formats Recurse batch information."""

    def test_simple_fall_batch(self):
        """Test processing a simple name with Fall batch."""
        name, batch = process_batch("Sharon Sung (F1'25)")
        assert name == "Sharon Sung"
        assert batch == "Fall 1, 2025"

    def test_name_with_pronouns(self):
        """Test processing a name with pronouns before batch."""
        name, batch = process_batch("Adrien Lynch (he/him) (F1'25)")
        assert name == "Adrien Lynch"
        assert batch == "Fall 1, 2025"

    def test_spring_batch(self):
        """Test processing Spring batch."""
        name, batch = process_batch("John Doe (Sp1'24)")
        assert name == "John Doe"
        assert batch == "Spring 1, 2024"

    def test_summer_1_batch(self):
        """Test processing Summer 1 batch."""
        name, batch = process_batch("Jane Smith (S1'23)")
        assert name == "Jane Smith"
        assert batch == "Summer 1, 2023"

    def test_summer_2_batch(self):
        """Test processing Summer 2 batch."""
        name, batch = process_batch("Alex Brown (S2'23)")
        assert name == "Alex Brown"
        assert batch == "Summer 2, 2023"

    def test_winter_batch(self):
        """Test processing Winter batch."""
        name, batch = process_batch("Sam Wilson (W1'24)")
        assert name == "Sam Wilson"
        assert batch == "Winter 1, 2024"

    def test_fall_2_batch(self):
        """Test processing Fall 2 batch."""
        name, batch = process_batch("Taylor Green (F2'25)")
        assert name == "Taylor Green"
        assert batch == "Fall 2, 2025"

    def test_multiple_spaces_in_name(self):
        """Test processing name with multiple spaces."""
        name, batch = process_batch("Mary Jane Watson (F1'25)")
        assert name == "Mary Jane Watson"
        assert batch == "Fall 1, 2025"

    def test_hyphenated_name(self):
        """Test processing hyphenated name."""
        name, batch = process_batch("Anne-Marie Smith (Sp1'24)")
        assert name == "Anne-Marie Smith"
        assert batch == "Spring 1, 2024"
