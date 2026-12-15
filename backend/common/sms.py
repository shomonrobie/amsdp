"""Provider-independent SMS boundary status (VS-08 / Architecture §I.3.2).

POB-27 makes SMS OTP the only channel for signup and login, and defers the SMS
provider module (`WPA-13`) to a separate, separately-authorised package.  The
repository has no provider module, no selected provider and no credentials, so
the honest answer is **not configured**.  Callers must fail closed rather than
substitute email, password-only or a console channel.

`patient_accounts` enabling and patient login check this single predicate.
Tests exercise the configured branch by monkeypatching it, never by pretending
a provider exists in this environment.
"""


def sms_channel_configured() -> bool:
    """True only when a working SMS verification channel exists.

    Today it never does: no provider module is implemented or selected
    (GATE-MSG / GATE-CRED / VS-12).  Returning ``False`` is the designed
    fail-closed answer, not a defect to work around.
    """
    return False
