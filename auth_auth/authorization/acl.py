'''
A list attached to a resource that explicitly names who can do what.
Like Unix file permissions or Google Docs sharing.
'''

## For each of the user grant/check or revoke with the help of ACL

## ACL 


from dataclasses import dataclass, field

@dataclass
class ACL:
    resource_id: str
    entries: dict[str, set[str]] = field(default_factory=dict)  # user_id → {permissions}

    def grant(self, user_id: str, permission: str):
        self.entries.setdefault(user_id, set()).add(permission)

    def revoke(self, user_id: str, permission: str):
        if user_id in self.entries:
            self.entries[user_id].discard(permission)

    def check(self, user_id: str, permission: str) -> bool:
        return permission in self.entries.get(user_id, set())

# --- Usage ---
doc_acl = ACL("document_42")
doc_acl.grant("alice", "read")
doc_acl.grant("alice", "write")
doc_acl.grant("bob",   "read")

print(doc_acl.check("alice", "write"))    # True
print(doc_acl.check("bob",   "write"))    # False
doc_acl.revoke("alice", "write")
print(doc_acl.check("alice", "write"))    # False




