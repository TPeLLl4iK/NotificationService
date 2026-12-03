from src.backend.repositories.patterns import PatternsRepository
from src.backend.repositories.users import UsersRepository
from src.backend.repositories.notifications import NotificationsRepositry
from src.backend.repositories.mailings import MailingsRepositry

class DBManager:
    def __init__(self, session_factory):
        self.session_factory = session_factory


    async def __aenter__(self):
        self.session = self.session_factory()

        self.patterns = PatternsRepository(self.session)
        self.users = UsersRepository(self.session)
        self.notifications = NotificationsRepositry(self.session)
        self.mailings = MailingsRepositry(self.session)

        return self

    async def __aexit__(self, *args):
        await self.session.rollback()
        await self.session.close()

    async def commit(self):
        await self.session.commit()
