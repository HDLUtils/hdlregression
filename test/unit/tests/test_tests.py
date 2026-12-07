# ================================================================================================================================
#  Copyright 2021 Bitvis
#  Licensed under the Apache License, Version 2.0 (the "License"); you may not use this file except in compliance with the License.
#  You may obtain a copy of the License at http://www.apache.org/licenses/LICENSE-2.0 and in the provided LICENSE.TXT.
#
#  Unless required by applicable law or agreed to in writing, software distributed under the License is distributed on
#  an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#  See the License for the specific language governing permissions and limitations under the License.
# ================================================================================================================================
#  Note : Any functionality not explicitly described in the documentation is subject to change at any time
# --------------------------------------------------------------------------------------------------------------------------------

import sys
import os
import platform
import shutil
import pytest
import subprocess

from hdlregression import HDLRegression


if len(sys.argv) >= 2:
    """
    Remove pytest from argument list
    """
    sys.argv.pop(1)


def get_file_path(path) -> str:
    """
    Adjust file paths to match running directory.
    """
    TEST_DIR = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(TEST_DIR, path)


def clear_output():
    if os.path.isdir("./hdlregression"):
        shutil.rmtree("./hdlregression")


def setup_function():
    if os.path.isdir("./hdlregression"):
        print("WARNING! hdlregression folder already exist!")


def tear_down_function():
    if os.path.isdir("./hdlregression"):
        shutil.rmtree("./hdlregression")


def is_simulator_installed(simulator):
    version = "-version" if simulator == "vsim" else "--version"
    try:
        subprocess.run([simulator, version], check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def is_folder_present(folder_path):
    return os.path.isdir(folder_path)


@pytest.fixture(scope="session")
def sim_env():
    # Detect platform and simulators
    platform_info = platform.system()
    modelsim_installed = is_simulator_installed("vsim")
    ghdl_installed = is_simulator_installed("ghdl")
    nvc_installed = is_simulator_installed("nvc")
    simulator = (
        "MODELSIM"
        if modelsim_installed
        else "NVC"
        if nvc_installed
        else "GHDL"
        if ghdl_installed
        else ""
    )

    return {
        "platform": platform_info,
        "modelsim": modelsim_installed,
        "ghdl": ghdl_installed,
        "nvc": nvc_installed,
        "simulator": simulator,
    }


def test_number_of_tests(sim_env, tb_path):
    clear_output()
    hr = HDLRegression(simulator=sim_env["simulator"])

    filename = tb_path + "/tb_passing.vhd"
    filename = get_file_path(filename)
    hr.add_files(filename, "test_lib")
    hr.set_result_check_string("passing testcase")

    result = hr.start()

    (pass_list, fail_list, not_run_list) = hr.get_results()

    assert result == 0, "check number of failing tests"
    assert len(fail_list) == 0, "check number of failing tests"
    assert len(pass_list) == 1, "check number of passing tests"
    assert len(not_run_list) == 0, "check number of not run tests"


def test_sequencer_generated_testcases(sim_env, tb_path):
    from hdlregression.hdlregression_pkg import (
        request_libraries_prepare,
        organize_libraries_by_dependency,
    )

    clear_output()
    simulator = sim_env["simulator"]
    hr = HDLRegression(simulator=simulator)

    filename = tb_path + "/tb_testcase.vhd"
    filename = get_file_path(filename)

    hr.add_files(filename, "test_lib")

    request_libraries_prepare(project=hr)
    organize_libraries_by_dependency(project=hr)

    runner = hr._get_runner_object(simulator)
    runner.prepare_test_modules_and_objects(old_tc_list=[])

    run_tests = runner.testbuilder.get_list_of_tests_to_run()

    for test in run_tests:
        assert 2 == test.get_testcase_name().count(
            "."
        ), "check testcase from GC_TESTCASE (%s)" % (test)

    assert len(run_tests) == 3, "check number of generated tests"


def test_library_order_keeps_added_order(sim_env, tb_path):
    """
    A library depending on the last added library should not move that
    library ahead of the libraries it has no dependency to.
    """
    from hdlregression.hdlregression_pkg import organize_libraries_by_dependency

    clear_output()
    hr = HDLRegression(simulator=sim_env["simulator"])

    filename = tb_path + "/passing_compile.vhd"
    filename = get_file_path(filename)

    hr.add_files(filename, "tb_lib")
    hr.add_files(filename, "lib_1", parse_file=False)
    hr.add_files(filename, "lib_2", parse_file=False)
    hr.add_files(filename, "lib_3", parse_file=False)
    hr.set_dependency("tb_lib", ["lib_3", "ieee"])

    for lib in hr.library_container.get():
        lib.set_need_compile(True)

    organize_libraries_by_dependency(project=hr)

    lib_names = [lib.get_name() for lib in hr.library_container.get()]
    assert lib_names == ["lib_1", "lib_2", "lib_3", "tb_lib"], "check library order"


def test_library_order_with_recursive_dependency(sim_env, tb_path):
    """
    Libraries with a recursive dependency are placed last, in the order
    they were added, and no library is removed.
    """
    from hdlregression.hdlregression_pkg import organize_libraries_by_dependency

    clear_output()
    hr = HDLRegression(simulator=sim_env["simulator"])

    filename = tb_path + "/passing_compile.vhd"
    filename = get_file_path(filename)

    hr.add_files(filename, "lib_1", parse_file=False)
    hr.add_files(filename, "lib_2", parse_file=False)
    hr.add_files(filename, "lib_3", parse_file=False)
    hr.set_dependency("lib_1", ["lib_2"])
    hr.set_dependency("lib_2", ["lib_1"])

    for lib in hr.library_container.get():
        lib.set_need_compile(True)

    organize_libraries_by_dependency(project=hr)

    lib_names = [lib.get_name() for lib in hr.library_container.get()]
    assert lib_names == ["lib_3", "lib_1", "lib_2"], "check library order"
