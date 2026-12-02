from enum import IntEnum


class RadarHubType(IntEnum):
    Unknown = 0
    Handshake = 1
    Control = 2
    Health = 3
    Image = 4
    Scope = 5
    Response = 6
    ClearScreen = 7
    RadialZ = 16
    RadialV = 17
    RadialW = 18
    RadialD = 19
    RadialP = 20
    RadialR = 21
    SweepZ = 32
    SweepV = 33
    SweepW = 34
    SweepD = 35
    SweepP = 36
    SweepR = 37
