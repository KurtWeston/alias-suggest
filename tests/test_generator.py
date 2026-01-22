"""Tests for alias generator."""
import pytest
from alias_suggest.generator import AliasGenerator


class TestAliasGenerator:
    """Test AliasGenerator class."""

    def test_generate_suggestions_basic(self):
        """Test basic alias generation."""
        candidates = [
            ("docker ps -a --format='{{.Names}}'", 5, 0.8),
            ("kubectl get pods -n production", 3, 0.6)
        ]
        
        generator = AliasGenerator()
        suggestions = generator.generate_suggestions(candidates)
        
        assert len(suggestions) == 2
        assert all('alias' in s for s in suggestions)
        assert all('command' in s for s in suggestions)
        assert all('frequency' in s for s in suggestions)

    def test_generate_name_abbreviations(self):
        """Test alias name generation with common abbreviations."""
        generator = AliasGenerator()
        
        name1 = generator._generate_name("docker ps -a")
        name2 = generator._generate_name("git status")
        name3 = generator._generate_name("kubectl get pods")
        
        assert 'd' in name1
        assert 'g' in name2
        assert 'k' in name3

    def test_unique_alias_names(self):
        """Test that duplicate names are avoided."""
        candidates = [
            ("docker ps -a", 5, 0.8),
            ("docker ps", 4, 0.7),
            ("docker images", 3, 0.6)
        ]
        
        generator = AliasGenerator()
        suggestions = generator.generate_suggestions(candidates)
        
        names = [s['alias'] for s in suggestions]
        assert len(names) == len(set(names))

    def test_keystrokes_saved_calculation(self):
        """Test keystrokes saved calculation."""
        candidates = [
            ("docker ps -a --format='{{.Names}}'", 10, 0.8)
        ]
        
        generator = AliasGenerator()
        suggestions = generator.generate_suggestions(candidates)
        
        cmd_len = len(candidates[0][0])
        alias_len = len(suggestions[0]['alias'])
        expected = (cmd_len - alias_len) * 10
        
        assert suggestions[0]['keystrokes_saved'] == expected

    def test_extract_keywords(self):
        """Test keyword extraction from commands."""
        generator = AliasGenerator()
        
        keywords = generator._extract_keywords("docker ps -a --format")
        assert 'docker' in keywords
        assert 'ps' in keywords
        
        keywords = generator._extract_keywords("git log --oneline")
        assert 'git' in keywords
        assert 'log' in keywords