"""Tests for command analyzer."""
import pytest
from collections import Counter
from alias_suggest.analyzer import CommandAnalyzer


class TestCommandAnalyzer:
    """Test CommandAnalyzer class."""

    def test_get_statistics(self):
        """Test basic statistics calculation."""
        commands = Counter({
            "git status": 10,
            "docker ps": 5,
            "ls -la": 3
        })
        
        analyzer = CommandAnalyzer(commands)
        stats = analyzer.get_statistics()
        
        assert stats['total'] == 18
        assert stats['unique'] == 3
        assert stats['top_commands'][0] == ("git status", 10)

    def test_find_alias_candidates_frequency(self):
        """Test filtering by minimum frequency."""
        commands = Counter({
            "docker ps -a --format='{{.Names}}'" * 2: 5,
            "kubectl get pods -n production": 2,
            "git log --oneline --graph --all": 4
        })
        
        analyzer = CommandAnalyzer(commands)
        candidates = analyzer.find_alias_candidates(min_frequency=3, min_length=30)
        
        assert len(candidates) == 2
        assert all(freq >= 3 for _, freq, _ in candidates)

    def test_find_alias_candidates_length(self):
        """Test filtering by minimum length."""
        commands = Counter({
            "ls": 10,
            "docker ps -a --format='{{.Names}}'": 5
        })
        
        analyzer = CommandAnalyzer(commands)
        candidates = analyzer.find_alias_candidates(min_frequency=1, min_length=30)
        
        assert len(candidates) == 1
        assert len(candidates[0][0]) >= 30

    def test_calculate_score_complexity(self):
        """Test score calculation with complexity bonus."""
        commands = Counter({
            "simple command": 5,
            "docker ps | grep running && echo done": 5
        })
        
        analyzer = CommandAnalyzer(commands)
        candidates = analyzer.find_alias_candidates(min_frequency=1, min_length=10)
        
        complex_score = next(score for cmd, _, score in candidates if '|' in cmd)
        simple_score = next(score for cmd, _, score in candidates if '|' not in cmd)
        
        assert complex_score > simple_score

    def test_exclude_existing_aliases(self):
        """Test that existing alias commands are excluded."""
        commands = Counter({
            "alias gs='git status'": 10,
            "docker ps -a --format='{{.Names}}'": 5
        })
        
        analyzer = CommandAnalyzer(commands)
        candidates = analyzer.find_alias_candidates(min_frequency=1, min_length=10)
        
        assert len(candidates) == 1
        assert not any('alias' in cmd for cmd, _, _ in candidates)