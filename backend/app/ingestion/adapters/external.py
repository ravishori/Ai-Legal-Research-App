from app.ingestion.adapters.base import LegalSourceAdapter
from app.ingestion.adapters.stub import StubAdapter


class SupremeCourtAdapter(StubAdapter, LegalSourceAdapter):
    def source_id(self) -> str:
        return "sci"

    def source_name(self) -> str:
        return "Supreme Court of India"

    def source_type(self) -> str:
        return "court"

    def access_method(self) -> str:
        return "official public website (not connected)"

    def notes(self) -> str:
        return (
            "NOT CONNECTED. Official SCI access was not verified in Phase 1. "
            "No scraping, login, or CAPTCHA bypass is implemented."
        )


class HighCourtsAdapter(StubAdapter, LegalSourceAdapter):
    def source_id(self) -> str:
        return "high-courts"

    def source_name(self) -> str:
        return "Selected High Courts"

    def source_type(self) -> str:
        return "court"

    def access_method(self) -> str:
        return "official public websites (not connected)"

    def notes(self) -> str:
        return (
            "NOT CONNECTED. High Court e-courts/judgment portals were not verified. "
            "Sample High Court records live in the Sample/Test Dataset only."
        )


class IndiaCodeAdapter(StubAdapter, LegalSourceAdapter):
    def source_id(self) -> str:
        return "india-code"

    def source_name(self) -> str:
        return "India Code"

    def source_type(self) -> str:
        return "legislation"

    def access_method(self) -> str:
        return "official India Code portal (not connected)"

    def notes(self) -> str:
        return (
            "NOT CONNECTED. Automated India Code collection is not implemented. "
            "Sample legislation records are labeled SAMPLE / TEST DATA."
        )


class GovernmentGazetteAdapter(StubAdapter, LegalSourceAdapter):
    def source_id(self) -> str:
        return "gazette"

    def source_name(self) -> str:
        return "Government Sources"

    def source_type(self) -> str:
        return "government"

    def access_method(self) -> str:
        return "official gazette / legislation sources (not connected)"

    def notes(self) -> str:
        return (
            "NOT CONNECTED. Gazette/government bulk access was not verified. "
            "No documents were downloaded from this source."
        )
