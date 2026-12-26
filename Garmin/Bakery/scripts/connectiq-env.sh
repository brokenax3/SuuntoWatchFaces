#!/bin/sh

# Source this file from another script. It finds the SDK selected in Garmin's SDK Manager
# (same approach as ottai-garmin/scripts/connectiq-env.sh, with the Linux and Windows/Git Bash locations added).
if [ -z "${CONNECTIQ_HOME:-}" ]; then
    case "$(uname -s)" in
        Darwin) CONNECTIQ_HOME="$HOME/Library/Application Support/Garmin/ConnectIQ" ;;
        MINGW*|MSYS*|CYGWIN*) CONNECTIQ_HOME="$APPDATA/Garmin/ConnectIQ" ;;
        *) CONNECTIQ_HOME="$HOME/.Garmin/ConnectIQ" ;;
    esac
fi
CONNECTIQ_SDK_CONFIG="$CONNECTIQ_HOME/current-sdk.cfg"

if [ ! -f "$CONNECTIQ_SDK_CONFIG" ]; then
    echo "Connect IQ SDK Manager has not selected an SDK: $CONNECTIQ_SDK_CONFIG" >&2
    return 1 2>/dev/null || exit 1
fi

CONNECTIQ_SDK=$(tr -d '\r\n' < "$CONNECTIQ_SDK_CONFIG")
case "$(uname -s)" in
    # Git Bash: C:\Users\... becomes /c/Users/...
    MINGW*|MSYS*|CYGWIN*) CONNECTIQ_SDK=$(cygpath -u "$CONNECTIQ_SDK") ;;
esac
CONNECTIQ_SDK=${CONNECTIQ_SDK%/}

if [ ! -e "$CONNECTIQ_SDK/bin/monkeyc" ] && [ ! -e "$CONNECTIQ_SDK/bin/monkeyc.bat" ]; then
    echo "Monkey C compiler not found in selected SDK: $CONNECTIQ_SDK" >&2
    return 1 2>/dev/null || exit 1
fi

if [ -z "${JAVA_HOME:-}" ] && [ -d /opt/homebrew/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home ]; then
    JAVA_HOME=/opt/homebrew/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home
    export JAVA_HOME
fi
if [ -n "${JAVA_HOME:-}" ]; then
    PATH="$JAVA_HOME/bin:$PATH"
    export PATH
fi
export CONNECTIQ_SDK

# Windows has .bat files in place of the shell scripts
sdk_tool() {
    if [ -e "$CONNECTIQ_SDK/bin/$1.bat" ]; then echo "$CONNECTIQ_SDK/bin/$1.bat"; else echo "$CONNECTIQ_SDK/bin/$1"; fi
}
