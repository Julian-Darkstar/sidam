#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/../.."
task_test_dir=$(mktemp -d)
trap 'rm -rf "$task_test_dir"' EXIT
cc -std=c11 -Wall -Wextra -Werror -Ifirmware/main firmware/main/sidam_prealert.c firmware/tests/prealert_test.c -o "$task_test_dir/prealert"
"$task_test_dir/prealert"
cc -std=c11 -Wall -Wextra -Werror -Ifirmware/main firmware/main/sidam_detector.c firmware/tests/detector_test.c -lm -o "$task_test_dir/detector"
"$task_test_dir/detector"
cc -std=c11 -Wall -Wextra -Werror -Ifirmware/main firmware/main/sidam_detector.c firmware/main/sidam_prealert.c firmware/tests/detector_prealert_test.c -lm -o "$task_test_dir/integration"
"$task_test_dir/integration"

cc -std=c11 -Wall -Wextra -Werror -Ifirmware/main firmware/main/sidam_detector.c firmware/main/sidam_replay.c firmware/main/sidam_prealert.c firmware/tests/replay_test.c -lm -o "$task_test_dir/replay"
"$task_test_dir/replay"
cc -std=c11 -Wall -Wextra -Werror -Ifirmware/main firmware/main/sidam_detector.c firmware/main/sidam_prealert.c firmware/tests/soft_profile_test.c -lm -o "$task_test_dir/soft"
"$task_test_dir/soft"
cc -std=c11 -Wall -Wextra -Werror -Ifirmware/main firmware/main/sidam_prealert.c firmware/main/sidam_button.c firmware/tests/button_test.c -o "$task_test_dir/button"
"$task_test_dir/button"
cc -std=c11 -Wall -Wextra -Werror -Ifirmware/main firmware/main/sidam_imu_unpack_ref.c firmware/tests/imu_unpack_test.c -o "$task_test_dir/unpack"
"$task_test_dir/unpack"
