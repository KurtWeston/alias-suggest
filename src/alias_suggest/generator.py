"""Generate smart alias names and definitions."""
import re
from typing import List, Dict, Tuple


class AliasGenerator:
    """Generate alias names and format definitions."""
    
    COMMON_ABBREV = {
        'docker': 'd',
        'kubernetes': 'k',
        'kubectl': 'k',
        'git': 'g',
        'python': 'py',
        'npm': 'n',
        'yarn': 'y',
        'cargo': 'c',
        'build': 'b',
        'test': 't',
        'deploy': 'd',
        'install': 'i',
        'update': 'u',
        'list': 'l',
        'search': 's',
        'remove': 'r',
        'delete': 'd',
        'create': 'c',
        'show': 's',
        'get': 'g',
    }
    
    def __init__(self):
        self.used_names = set()
    
    def _extract_keywords(self, command: str) -> List[str]:
        """Extract meaningful keywords from command."""
        parts = command.split()
        keywords = []
        
        for i, part in enumerate(parts[:4]):
            clean = re.sub(r'[^a-z0-9]', '', part.lower())
            if clean and len(clean) > 1:
                keywords.append(clean)
        
        return keywords
    
    def _generate_name(self, command: str) -> str:
        """Generate a smart alias name."""
        keywords = self._extract_keywords(command)
        
        if not keywords:
            return self._generate_fallback_name()
        
        name_parts = []
        for keyword in keywords[:3]:
            if keyword in self.COMMON_ABBREV:
                name_parts.append(self.COMMON_ABBREV[keyword])
            else:
                name_parts.append(keyword[:2])
        
        base_name = ''.join(name_parts)
        
        if base_name not in self.used_names:
            self.used_names.add(base_name)
            return base_name
        
        for i in range(2, 10):
            variant = f"{base_name}{i}"
            if variant not in self.used_names:
                self.used_names.add(variant)
                return variant
        
        return self._generate_fallback_name()
    
    def _generate_fallback_name(self) -> str:
        """Generate fallback alias name."""
        i = 1
        while True:
            name = f"alias{i}"
            if name not in self.used_names:
                self.used_names.add(name)
                return name
            i += 1
    
    def generate_suggestions(self, candidates: List[Tuple[str, int, float]]) -> List[Dict]:
        """Generate alias suggestions with names and stats."""
        suggestions = []
        
        for command, frequency, score in candidates:
            alias_name = self._generate_name(command)
            keystrokes_saved = (len(command) - len(alias_name)) * frequency
            
            suggestions.append({
                'alias': alias_name,
                'command': command,
                'frequency': frequency,
                'score': score,
                'keystrokes_saved': keystrokes_saved,
            })
        
        return suggestions
