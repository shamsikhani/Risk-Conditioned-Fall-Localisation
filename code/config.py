from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


FALL_OUTCOMES = {"fell", "unseated rider", "brought down", "slipped up"}
JUMP_RACE_TYPES = {"Hurdle", "Chase"}

LEAKAGE_COLUMNS = {
    "RaceFalls",
    "MeetFalls",
    "RacePUs",
    "MeetPUs",
    "SameDayFalls",
    "FollowingForm",
    "Falls",
}

NUMERIC_FEATURES = [
    "IsRightHanded",
    "RaceCardNumber",
    "RaceDistance",
    "FenceCount",
    "MeetRunners",
    "RaceRunners",
    "MaximumRunners",
    "TotalValue",
    "RacecourseTrackNHGradeID",
    "HorseAge",
    "AgeFirstRun",
    "HandicapRating",
    "FirstTimeOut",
    "DaysToPrevRun",
    "ObstableChange",
    "TrackObstacleRuns",
    "P2PRuns",
    "TrackGriefs",
    "P2PGriefs",
    "TrainerChange",
    "RiderAge",
    "RiderWeightAllowance",
    "DayRides",
    "RidesPrevWeek",
    "CareerRides",
    "PrevGriefs",
    "RiderFalls",
    "AvgWgt_lbs",
    "Weight_lbs",
    "WeightCarried_lbs",
    "StartingPrice",
    "prevform_len",
    "prevform_F",
    "prevform_U",
    "prevform_P",
    "prevform_R",
    "prevform_0",
    "prevform_digit_mean",
]

CATEGORICAL_FEATURES = [
    "RaceCourseName",
    "RaceType",
    "Going",
    "HorseSex",
    "JockeyType",
    "HandicapRatingQualifying",
    "RaceWorthOverX",
    "IsFestivalMeeting",
    "Pattern",
    "IsDefaultTrack",
    "IsEasyFixHurdles",
    "StarterRace",
    "StarterCat",
]


@dataclass(frozen=True)
class Phase2Config:
    project_root: Path = Path(__file__).resolve().parents[1]
    output_dir: Path = Path(__file__).resolve().parent / "outputs"
    test_start_year: int = 2023
    random_state: int = 7
    target_col: str = "target_fall"
    race_key_col: str = "race_key"
    year_col: str = "year"

    @property
    def default_runner_data(self) -> Path:
        return self.project_root / "data" / "private" / "runner_table.csv"
