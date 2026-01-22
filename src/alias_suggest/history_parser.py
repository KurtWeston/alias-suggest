"""Parse shell history files."""
import re
from pathlib import Path
from typing import List
from collections import Counter


class HistoryParser:
    """Parse bash and zsh history files."""
    
    SENSITIVE_PATTERNS = [
        r'password[=\s]',
        r'token[=\s]',
        r'api[_-]?key[=\s]',
        r'secret[=\s]',
        r'auth[=\s]',
        r'bearer\s',
    ]
    
    def __init__(self, history_file: str = None):
        self.history_file = self._find_history_file(history_file)
    
    def _find_history_file(self, custom_path: str = None) -> Path:
        """Find shell history file."""
        if custom_path:
            return Path(custom_path)
        
        home = Path.home()
        candidates = [
            home / '.zsh_history',
            home / '.bash_history',
            home / '.history',
        ]
        
        for candidate in candidates:
            if candidate.exists():
                return candidate
        
        raise FileNotFoundError("No shell history file found")
    
    def _is_sensitive(self, command: str) -> bool:
        """Check if command contains sensitive data."""
        cmd_lower = command.lower()
        return any(re.search(pattern, cmd_lower) for pattern in self.SENSITIVE_PATTERNS)
    
    def _clean_command(self, line: str) -> str:
        """Clean and normalize command line."""
        line = line.strip()
        
        if ':' in line and ';' in line:
            parts = line.split(';', 1)
            if len(parts) > 1:
                line = parts[1].strip()
        
        line = re.sub(r'\s+', ' ', line)
        return line
    
    def parse(self) -> Counter:
        """Parse history file and return command frequency."""
        commands = Counter()
        
        try:
            with open(self.history_file, 'r', errors='ignore') as f:
                for line in f:
                    cmd = self._clean_command(line)
                    
                    if not cmd or cmd.startswith('#'):
                        continue
                    
                    if self._is_sensitive(cmd):
                        continue
                    
                    if len(cmd) < 3:
                        continue
                    
                    commands[cmd] += 1
        except Exception as e:
            raise IOError(f"Failed to parse history file: {e}")
        
        return commands
