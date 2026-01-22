"""Tests for history parser."""
import pytest
from pathlib import Path
from collections import Counter
from alias_suggest.history_parser import HistoryParser


def test_parse_sample_history(tmp_path):
    """Test parsing sample history file."""
    history_file = tmp_path / "history"
    history_file.write_text(
        "git status\n"
        "git status\n"
        "docker ps -a\n"
        "ls -la\n"
    )
    
    parser = HistoryParser(str(history_file))
    commands = parser.parse()
    
    assert commands['git status'] == 2
    assert commands['docker ps -a'] == 1
    assert commands['ls -la'] == 1


def test_filter_sensitive_commands(tmp_path):
    """Test filtering commands with sensitive data."""
    history_file = tmp_path / "history"
    history_file.write_text(
        "export PASSWORD=secret123\n"
        "curl -H 'Authorization: Bearer token123'\n"
        "git status\n"
    )
    
    parser = HistoryParser(str(history_file))
    commands = parser.parse()
    
    assert 'git status' in commands
    assert len([c for c in commands if 'password' in c.lower()]) == 0
    assert len([c for c in commands if 'bearer' in c.lower()]) == 0


def test_clean_zsh_history_format(tmp_path):
    """Test cleaning zsh history format."""
    history_file = tmp_path / "history"
    history_file.write_text(
        ": 1234567890:0;git status\n"
        ": 1234567891:0;docker ps\n"
    )
    
    parser = HistoryParser(str(history_file))
    commands = parser.parse()
    
    assert 'git status' in commands
    assert 'docker ps' in commands
