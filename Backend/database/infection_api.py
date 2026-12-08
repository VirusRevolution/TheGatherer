class InfectionExperimentDB:
    """
    This class is an INTERFACE that abstracts methods required for infection experiment management.

    Methods we want to use in our application logic are defined here.
    The actual implementations are in the DB-specific implementations, e.g. mariadb.py
    """

    def _create_infection_tables(self):
        pass