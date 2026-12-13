# Client Transport Validation

## Scope

The client service subsystem accepts a configurable API base URL from game configuration, the `ZNEON_GAME_API_URL` environment variable, or the `-ZNeonApi=` command-line option. The transport policy requires HTTPS for remote endpoints and permits HTTP only for numeric loopback development endpoints.

## Port parsing invariant

A TCP port must contain decimal digits only and resolve to the inclusive range 1–65535. The parser must validate the next digit against the maximum before performing multiplication or addition:

```cpp
const int32 Digit = Character - TEXT('0');
if (Value > (65535 - Digit) / 10)
{
    return false;
}
Value = Value * 10 + Digit;
```

This ordering prevents signed `int32` overflow for arbitrarily long numeric input. Leading zeroes are accepted when the resulting value remains in range.

## Regression coverage

The Unreal automation test `NeonDrive.Security.ServiceBaseUrlValidation` covers:
- maximum valid port and leading-zero input;
- invalid zero and out-of-range ports;
- a 4,096-digit numeric port, which must be rejected without overflow;
- the existing HTTP(S), authority, and loopback URL cases.

## Verification boundary

The source change and regression assertions are committed on a dedicated branch. They are not considered compile- or runtime-verified until the Unreal Engine 5.8 automation target runs on a compatible self-hosted runner. Do not merge based solely on static inspection or unrelated Go/web CI.

## Remaining risks

- The custom authority and IPv6 parser still requires differential testing against the exact Unreal HTTP URL parser used at runtime.
- Resume-key persistence remains a separate issue: the current implementation writes the key to a plaintext file under the project Saved directory. This patch does not remediate credential storage.
- Packaged client/server transport and Unreal-to-Go end-to-end behavior remain unverified.
