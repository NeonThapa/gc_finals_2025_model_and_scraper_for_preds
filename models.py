from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class PlayerStats:
    name: str
    team: str
    agent: str
    rating: float
    acs: int
    kills: int
    deaths: int
    assists: int
    plus_minus: int
    kast: str  # Percentage string
    adr: float
    hs_percent: str # Percentage string
    fk: int
    fd: int
    fk_fd_diff: int

@dataclass
class MapStats:
    map_name: str
    score_team_a: int
    score_team_b: int
    players: List[PlayerStats] = field(default_factory=list)

@dataclass
class Match:
    id: str
    team_a: str
    team_b: str
    score_team_a: int
    score_team_b: int
    maps: List[MapStats] = field(default_factory=list)
