from passlib.context import CryptContext

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password, hashed_password) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


print(get_password_hash('programmist1'))
print(verify_password('programmist1',
      '$2b$12$Tzez2hsPrYMRRrMsqpsIrO7n8Vph56glBbT8kZxp0SQJNoNCx6xa.'))
