"""Analyze command patterns and score alias candidates."""
from collections import Counter
from typing import List, Dict, Tuple


class CommandAnalyzer:
    """Analyze command frequency and patterns."""
    
    def __init__(self, commands: Counter):
        self.commands = commands
    
    def get_statistics(self) -> Dict:
        """Get command statistics."""
        total = sum(self.commands.values())
        unique = len(self.commands)
        top_commands = self.commands.most_common(50)
        
        return {
            'total': total,
            'unique': unique,
            'top_commands': top_commands,
        }
    
    def _calculate_score(self, command: str, frequency: int) -> float:
        """Calculate alias candidate score."""
        length_score = min(len(command) / 100, 1.0)
        freq_score = min(frequency / 20, 1.0)
        
        complexity_bonus = 0
        if '|' in command:
            complexity_bonus += 0.2
        if any(op in command for op in ['&&', '||', ';']):
            complexity_bonus += 0.1
        if command.count(' ') > 3:
            complexity_bonus += 0.1
        
        score = (length_score * 0.4) + (freq_score * 0.5) + complexity_bonus
        return min(score, 1.0)
    
    def find_alias_candidates(self, min_frequency: int = 3, min_length: int = 30) -> List[Tuple[str, int, float]]:
        """Find commands worth aliasing."""
        candidates = []
        
        for command, frequency in self.commands.items():
            if frequency < min_frequency:
                continue
            
            if len(command) < min_length:
                continue
            
            if command.startswith('alias '):
                continue
            
            score = self._calculate_score(command, frequency)
            candidates.append((command, frequency, score))
        
        candidates.sort(key=lambda x: x[2], reverse=True)
        return candidates
