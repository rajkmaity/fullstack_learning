'''
Access is governed by written policies (rules), 
often evaluated by a policy engine. 
OPA (Open Policy Agent) is a popular choice.
'''

# Example using OPA-style policy logic in pure Python






from dataclasses import dataclass


## Policy class :
    # defintion string and 
    # a function that return Boolean ( how the policy is evaluated) 
    
    
@dataclass
class Policy:
    name: str
    condition: callable    # a function that returns True/False

## Engine : where policy can be added. 
## evalute : given the context decide if all the policies are met or not. 


## User (context) -- > Check for a particular policy - > Policy engine checks 

class PolicyEngine:
    def __init__(self):
        self.policies: list[Policy] = []

    def add_policy(self, policy: Policy):
        self.policies.append(policy)

    def evaluate(self, context: dict) -> bool:
        return all(p.condition(context) for p in self.policies)

# --- Define policies ---
engine = PolicyEngine()

engine.add_policy(Policy(
    "must_be_authenticated",
    lambda ctx: ctx.get("authenticated") is True
))
engine.add_policy(Policy(
    "must_own_resource_or_be_admin",
    lambda ctx: ctx["user_id"] == ctx["resource_owner"] or ctx.get("role") == "admin"
))
engine.add_policy(Policy(
    "read_only_on_weekends",
    lambda ctx: ctx["action"] == "read" if ctx.get("is_weekend") else True
))

# --- Evaluate ---
context = {
    "authenticated": True,
    "user_id": "alice",
    "resource_owner": "alice",
    "role": "editor",
    "action": "write",
    "is_weekend": False,
}

print("Access granted:", engine.evaluate(context))   # True



def test_authentication_policy():
    """Test must_be_authenticated policy"""
    engine = PolicyEngine()
    engine.add_policy(Policy(
        "must_be_authenticated",
        lambda ctx: ctx.get("authenticated") is True
    ))
    
    # Should pass when authenticated
    assert engine.evaluate({"authenticated": True}) == True, "Auth policy should pass when authenticated"
    
    # Should fail when not authenticated
    assert engine.evaluate({"authenticated": False}) == False, "Auth policy should fail when not authenticated"
    print("✓ test_authentication_policy passed")

def test_ownership_policy():
    """Test must_own_resource_or_be_admin policy"""
    engine = PolicyEngine()
    engine.add_policy(Policy(
        "must_own_resource_or_be_admin",
        lambda ctx: ctx["user_id"] == ctx["resource_owner"] or ctx.get("role") == "admin"
    ))
    
    # Should pass when user owns resource
    assert engine.evaluate({"user_id": "alice", "resource_owner": "alice", "role": "editor"}) == True
    
    # Should pass when user is admin
    assert engine.evaluate({"user_id": "bob", "resource_owner": "alice", "role": "admin"}) == True
    
    # Should fail when user doesn't own and isn't admin
    assert engine.evaluate({"user_id": "bob", "resource_owner": "alice", "role": "editor"}) == False
    print("✓ test_ownership_policy passed")

def test_weekend_policy():
    """Test read_only_on_weekends policy"""
    engine = PolicyEngine()
    engine.add_policy(Policy(
        "read_only_on_weekends",
        lambda ctx: ctx["action"] == "read" if ctx.get("is_weekend") else True
    ))
    
    # Should pass for read on weekend
    assert engine.evaluate({"action": "read", "is_weekend": True}) == True
    
    # Should fail for write on weekend
    assert engine.evaluate({"action": "write", "is_weekend": True}) == False
    
    # Should pass for any action on weekday
    assert engine.evaluate({"action": "write", "is_weekend": False}) == True
    assert engine.evaluate({"action": "read", "is_weekend": False}) == True
    print("✓ test_weekend_policy passed")

def test_combined_policies():
    """Test all policies combined"""
    engine = PolicyEngine()
    engine.add_policy(Policy("must_be_authenticated", lambda ctx: ctx.get("authenticated") is True))
    engine.add_policy(Policy("must_own_resource_or_be_admin", lambda ctx: ctx["user_id"] == ctx["resource_owner"] or ctx.get("role") == "admin"))
    engine.add_policy(Policy("read_only_on_weekends", lambda ctx: ctx["action"] == "read" if ctx.get("is_weekend") else True))
    
    # All policies pass
    assert engine.evaluate({"authenticated": True, "user_id": "alice", "resource_owner": "alice", "role": "editor", "action": "write", "is_weekend": False}) == True
    
    # Auth policy fails
    assert engine.evaluate({"authenticated": False, "user_id": "alice", "resource_owner": "alice", "role": "editor", "action": "write", "is_weekend": False}) == False
    
    # Ownership policy fails
    assert engine.evaluate({"authenticated": True, "user_id": "bob", "resource_owner": "alice", "role": "editor", "action": "write", "is_weekend": False}) == False
    
    # Weekend policy fails
    assert engine.evaluate({"authenticated": True, "user_id": "alice", "resource_owner": "alice", "role": "editor", "action": "write", "is_weekend": True}) == False
    print("✓ test_combined_policies passed")

if __name__ == "__main__":
    test_authentication_policy()
    test_ownership_policy()
    test_weekend_policy()
    test_combined_policies()
    print("\n✓ All tests passed!")
    
    
    