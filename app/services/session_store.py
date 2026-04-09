class SessionStore:
    def __init__(self):
        self.sessions = {}

    def get_session(self, session_id: str):
        return self.sessions.get(session_id, {"history": [], "mfa_verified": False})

    def save_session(self, session_id: str, data: dict):
        self.sessions[session_id] = data

    def add_message(self, session_id: str, role: str, message: str):
        session = self.get_session(session_id)
        session["history"].append({"role": role, "content": message})
        self.save_session(session_id, session)

    def set_mfa_verified(self, session_id: str, value: bool):
        session = self.get_session(session_id)
        session["mfa_verified"] = value
        self.save_session(session_id, session)

    def is_mfa_verified(self, session_id: str):
        session = self.get_session(session_id)
        return session.get("mfa_verified", False)
    
    def get_history(self, session_id: str):
        session = self.get_session(session_id)
        return session.get("history", [])
    
    def get_attempt_count(self, session_id: str):
        session = self.get_session(session_id)
        return session.get("attempts", 1)
    
    def increment_attempts(self, session_id: str):
        session = self.get_session(session_id)
        session["attempts"] = session.get("attempts", 1) + 1
        self.save_session(session_id, session)
        
    def reset_attempts(self, session_id: str):
        session = self.get_session(session_id)
        session["attempts"] = 1
        self.save_session(session_id, session)

    def append_turn(self, session_id: str, role: str, message: str):
        session = self.get_session(session_id)

        history = session.get("history", [])
        history.append({
        "role": role,
        "content": message
        })

        session["history"] = history
        self.save_session(session_id, session)

# ✅ THIS LINE IS VERY IMPORTANT
session_store = SessionStore()