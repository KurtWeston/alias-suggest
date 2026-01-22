"""Tests for history parser."""
import pytest
from pathlib import Path
from collections import Counter
from alias_suggest.history_parser import HistoryParser


class TestHistoryParser:
    """Test HistoryParser class."""

    def test_parse_basic_commands(self, tmp_path):
        """Test parsing basic command history."""
        history = tmp_path / ".bash_history"
        history.write_text("ls -la\ngit status\nls -la\ngit commit\n")
        
        parser = HistoryParser(str(history))
        commands = parser.parse()
        
        assert commands["ls -la"] == 2
        assert commands["git status"] == 1
        assert len(commands) == 3

    def test_parse_zsh_format(self, tmp_path):
        """Test parsing zsh history format with timestamps."""
        history = tmp_path / ".zsh_history"
        history.write_text(": 1234567890:0;docker ps\n: 1234567891:0;kubectl get pods\n")
        
        parser = HistoryParser(str(history))
        commands = parser.parse()
        
        assert "docker ps" in commands
        assert "kubectl get pods" in commands

    def test_filter_sensitive_commands(self, tmp_path):
        """Test filtering commands with sensitive data."""
        history = tmp_path / ".bash_history"
        history.write_text("export API_KEY=secret123\nexport PASSWORD=pass\nls -la\n")
        
        parser = HistoryParser(str(history))
        commands = parser.parse()
        
        assert "ls -la" in commands
        assert len(commands) == 1

    def test_clean_whitespace(self, tmp_path):
        """Test command cleaning and normalization."""
        history = tmp_path / ".bash_history"
        history.write_text("  ls   -la  \n\tgit    status\n")
        
        parser = HistoryParser(str(history))
        commands = parser.parse()
        
        assert "ls -la" in commands
        assert "git status" in commands

    def test_no_history_file_error(self):
        """Test error when no history file found."""
        with pytest.raises(FileNotFoundError):
            HistoryParser("/nonexistent/path/.bash_history")


class TestSensitiveDetection:
    """Test sensitive data detection."""

    def test_detect_password(self, tmp_path):
        """Test password detection."""
        history = tmp_path / ".bash_history"
        history.write_text("mysql -u root -pMyPassword123\n")
        
        parser = HistoryParser(str(history))
        commands = parser.parse()
        
        assert len(commands) == 0

    def test_detect_token(self, tmp_path):
        """Test token detection."""
        history = tmp_path / ".bash_history"
        history.write_text("curl -H 'Authorization: Bearer token123'\n")
        
        parser = HistoryParser(str(history))
        commands = parser.parse()
        
        assert len(commands) == 0

    def test_allow_safe_commands(self, tmp_path):
        """Test that safe commands pass through."""
        history = tmp_path / ".bash_history"
        history.write_text("docker ps -a\nkubectl get pods\n")
        
        parser = HistoryParser(str(history))
        commands = parser.parse()
        
        assert len(commands) == 2