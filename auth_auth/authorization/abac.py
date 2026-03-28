'''
Access is granted based on attributes of the user, resource, and environment. 
Much more flexible but more complex to manage than RBAC.
'''

from dataclasses import dataclass
from datetime import datetime

## Define attribute 
## Create rule based on that attributes 
## provide accesse based on that.

@dataclass
class User:
    id: str
    department: str
    clearance_level: int

@dataclass
class Resource:
    name: str
    owner_id: str
    classification: int   # 1=public, 2=internal, 3=confidential
    department: str

@dataclass
class Environment:
    time: datetime
    ip_address: str

def can_access(user: User, resource: Resource, env: Environment) -> bool:
    # Rule 1: user clearance must meet resource classification
    if user.clearance_level < resource.classification:
        return False
    # Rule 2: same department OR admin clearance
    if user.department != resource.department and user.clearance_level < 5:
        return False
    # Rule 3: only during business hours
    if not (9 <= env.time.hour < 18):
        return False
    return True

# --- Usage ---
alice = User("alice", "engineering", clearance_level=3)
doc   = Resource("secret_spec.pdf", "bob", classification=2, department="engineering")
now   = Environment(datetime.now(), "192.168.1.10")

print(can_access(alice, doc, now))   # True/False depending on time


