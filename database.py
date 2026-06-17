

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-f02c390f468d45088668aa9c43e5b750-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE2NzA3NjMsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVkM2RhLTU0MDEtNzM0OC04ZDc5LTMwMDFhOGQ1ODIxYSJdfSwicnciOnsibnMiOlsiMDE5ZWQzZGEtNTQwMS03MzQ4LThkNzktMzAwMWE4ZDU4MjFhIl19fSwicmlkIjoiYjJkM2MyMWQtMTFjMy00NjIxLThjY2MtMThkNWEyYzQxNjk4In0.iIi05-Qd-27UiodAwTPHPabU69KwadKhmjj_MCAs8T1ntze-crlaiFHFmbhOmKNiZRhNAWTIcJw8oj74WkEFCQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

