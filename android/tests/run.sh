#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
task_test_dir=$(mktemp -d)
trap 'rm -rf "$task_test_dir"' EXIT
javac -d "$task_test_dir" app/src/main/java/mx/edu/sidam/EventProtocol.java app/src/main/java/mx/edu/sidam/PrealertState.java tests/ProtocolCheck.java
java -cp "$task_test_dir" ProtocolCheck
