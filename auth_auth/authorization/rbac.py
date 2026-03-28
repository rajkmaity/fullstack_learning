'''
Users are assigned roles, and roles have permissions. 
The most widely used model.

'''

## Define Role

## Define what can be done in that role

## For each user assign role
##    -- user can do what the role is allowed to do.



from enum import Enum

class Role(Enum):
    VIEWER = "viewer"
    EDITOR = "editor"
    ADMIN  = "admin"

# Define what each role can do
ROLE_PERMISSIONS = {
    Role.VIEWER: {"read"},
    Role.EDITOR: {"read", "write"},
    Role.ADMIN:  {"read", "write", "delete", "manage_users"},
}

class User:
    def __init__(self, username: str, role: Role):
        self.username = username
        self.role = role

    def can(self, action: str) -> bool:
        return action in ROLE_PERMISSIONS.get(self.role, set())

# --- Usage ---
alice = User("alice", Role.EDITOR)
bob   = User("bob",   Role.VIEWER)

print(f"alice: {alice.role}")
print(f"bob : {bob.role}")


print(f"alice can write: {alice.can("write")}")         # True
print(f"alice can delete: {alice.can("delete")}")        # False
print(f"bob can write: {bob.can("write")}")           # False



