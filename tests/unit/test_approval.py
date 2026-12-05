from app.security.approval import create_approval, verify_approval


def test_approval_is_bound_to_artifact_and_operation():
    approval = create_approval("print('safe')", "execute_tests", "test-secret")
    assert verify_approval("print('safe')", approval, "test-secret")
    assert not verify_approval("print('changed')", approval, "test-secret")
