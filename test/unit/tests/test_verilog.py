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

import pytest
import sys
import os
import platform
import shutil
import subprocess
from pathlib import Path

from hdlregression import HDLRegression
from hdlregression.run.testbuilder import TestBuilder as RegressionTestBuilder
from hdlregression.settings import SimulatorDetector


exp_modules = [
    "top",
    "fifo",
    "port_fsm",
    "switch",
    "simple_module",
    "mydesignsub",
    "tb_top",
    "half_adder",
    "half_adder_tb",
    "tb",
    "dff",
    "d_ff",
]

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
        else "NVC" if nvc_installed else "GHDL" if ghdl_installed else ""
    )

    return {
        "platform": platform_info,
        "modelsim": modelsim_installed,
        "ghdl": ghdl_installed,
        "nvc": nvc_installed,
        "simulator": simulator,
    }

@pytest.mark.modelsim
def test_verilog_modules(sim_env, tb_path):
    """
    Note! This test does not run any test cases.
    """
    if not sim_env["modelsim"]:
        pytest.skip("Modelsim not installed")
    else:
        clear_output()
        hr = HDLRegression(simulator=sim_env["simulator"])
    
        filename = tb_path + "/verilog/half_adder*.v"
        filename = get_file_path(filename)
        hr.add_files(filename, "verilog_lib")
    
        hr.start()
    
        library = hr._get_library_object("verilog_lib")
        file_list = library.get_hdlfile_list()
    
        assert len(file_list) == 2, "check verilog files in project"


@pytest.mark.modelsim
def test_compile_order(sim_env, tb_path):
    """
    Note! This test does not run any test cases.
    """
    if not sim_env["modelsim"]:
        pytest.skip("Modelsim not installed")
    else:
        clear_output()
        hr = HDLRegression(simulator=sim_env["simulator"])

        filename = tb_path + "/verilog/half_adder*.v"
        filename = get_file_path(filename)
        hr.add_files(filename, "verilog_lib")

        hr.start()

        library = hr._get_library_object("verilog_lib")
        file_list = library.get_hdlfile_list()

        assert (
            "half_adder.v" in file_list[0].get_filename_with_path()
        ), "check compile order"
        assert (
            "half_adder_tb.v" in file_list[1].get_filename_with_path()
        ), "check compile order"


@pytest.mark.modelsim
def test_module_name(sim_env, tb_path):
    """
    Note! This test does not run any test cases.
    """
    if not sim_env["modelsim"]:
        pytest.skip("Modelsim not installed")
    else:
        clear_output()
        hr = HDLRegression(simulator=sim_env["simulator"])

        filename = tb_path + "/verilog/half_adder*.v"
        filename = get_file_path(filename)
        hr.add_files(filename, "verilog_lib")

        hr.start()

        library = hr._get_library_object("verilog_lib")
        file_list = library.get_hdlfile_list()

        assert "half_adder" in file_list[0].get_name(), "check module name"
        assert "half_adder_tb" in file_list[1].get_name(), "check module name"


@pytest.mark.modelsim
def test_testbench_pragma(sim_env, tb_path):
    if not sim_env["modelsim"]:
        pytest.skip("Modelsim not installed")
    else:
        clear_output()
        hr = HDLRegression(simulator=sim_env["simulator"])

        filename = tb_path + "/verilog/half_adder*.v"
        filename = get_file_path(filename)
        hr.add_files(filename, "verilog_lib")

        hr.start()

        library = hr._get_library_object("verilog_lib")
        file_list = library.get_hdlfile_list()

        assert file_list[1].get_is_tb() == True, "check testbench pragma %s" % (file_list)


@pytest.mark.modelsim
def test_number_of_module_detected(sim_env, tb_path):
    if not sim_env["modelsim"]:
        pytest.skip("Modelsim not installed")
    else:
        clear_output()
        hr = HDLRegression(simulator=sim_env["simulator"])

        filename = tb_path + "/verilog/*.v"
        filename = get_file_path(filename)
        hr.add_files(filename, "verilog_lib")
        hr.set_result_check_string("Simulation end")

        hr.start()

        library = hr._get_library_object("verilog_lib")

        modules = library._get_list_of_lib_modules()

        names = [module.get_name() for module in modules]

        assert len(modules) == len(
            exp_modules
        ), "check number of detected verilog modules %s" % (names)


@pytest.mark.modelsim
def test_modules_detected(sim_env, tb_path):
    if not sim_env["modelsim"]:
        pytest.skip("Modelsim not installed")
    else:
        clear_output()
        hr = HDLRegression(simulator=sim_env["simulator"])

        filename = tb_path + "/verilog/*.v"
        filename = get_file_path(filename)
        hr.add_files(filename, "verilog_lib")
        hr.set_result_check_string("Simulation end")

        hr.start()

        library = hr._get_library_object("verilog_lib")

        modules = library._get_list_of_lib_modules()

        act_modules = [module.get_name() for module in modules]

        for act_module in act_modules:
            assert act_module in exp_modules, "check %s module" % (act_module)


@pytest.mark.modelsim
def test_sequencer_test_case(sim_env, tb_path):
    """
    Test sequencer test cases
    """
    if not sim_env["modelsim"]:
        pytest.skip("Modelsim not installed")
    else:
        clear_output()
        hr = HDLRegression(simulator="modelsim")

        filename = tb_path + "/tb_verilog.v"
        filename = get_file_path(filename)
        hr.add_files(filename, "verilog_lib")
        hr.set_result_check_string("Passing test :")

        rt = hr.start()

        num_failing_tests = hr.get_num_fail_tests()
        num_passing_tests = hr.get_num_pass_tests()

        assert rt == 0, "Check: successful run"
        assert num_failing_tests == 0, "Check: number of failing tests"
        assert num_passing_tests == 4, "Check: number of passing tests"


def create_parameter_project(tmp_path, monkeypatch):
    test_dir = Path(__file__).resolve().parents[2]
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", [sys.argv[0]])

    hr = HDLRegression(simulator="modelsim")
    hr.add_files(str(test_dir / "design" / "parameterized_design.v"), "verilog_lib")
    hr.add_files(str(test_dir / "tb" / "tb_verilog_parameters.v"), "verilog_lib")
    return hr


@pytest.mark.parametrize("width", [4, 7])
def test_verilog_parameter_is_selected(tmp_path, monkeypatch, width):
    monkeypatch.setattr(
        SimulatorDetector, "_validate_simulator_installed", lambda self, name: None
    )
    hr = create_parameter_project(tmp_path, monkeypatch)
    hr.add_generics(entity="tb_verilog_parameters", generics=["WIDTH", width])
    hr._prepare_libraries()

    builder = RegressionTestBuilder(hr)
    builder.build_tb_module_list()
    builder.build_list_of_tests_to_run([])
    tests = builder.get_list_of_tests_to_run()

    assert len(tests) == 1
    assert tests[0].get_tc() == "parameter_check"
    assert tests[0].get_gc_str() == f"-gGC_TESTCASE=parameter_check -gWIDTH={width}"


@pytest.mark.modelsim
@pytest.mark.skipif(shutil.which("vsim") is None, reason="Modelsim not installed")
@pytest.mark.parametrize("width", [4, 7])
def test_verilog_parameter_reaches_design(tmp_path, monkeypatch, width):
    hr = create_parameter_project(tmp_path, monkeypatch)
    hr.add_generics(entity="tb_verilog_parameters", generics=["WIDTH", width])
    hr.set_result_check_string(f"PASS WIDTH={width} RESULT={width * 3}")

    assert hr.start() == 0
    passed, failed, not_run = hr.get_results()
    assert len(passed) == 1
    assert not failed
    assert not not_run


@pytest.mark.parametrize(
    "version,com_options,expected",
    [
        (None, None, ["-vlog01compat"]),
        ("2001", None, ["-vlog01compat"]),
        (2005, None, []),
        ("2001", ["-quiet"], ["-quiet", "-vlog01compat"]),
        ("2001", ["-vlog01compat"], ["-vlog01compat"]),
        ("2005", ["-quiet", "-vlog01compat"], ["-quiet"]),
    ],
)
def test_verilog_version_compile_options(
    tmp_path, monkeypatch, version, com_options, expected
):
    monkeypatch.setattr(
        SimulatorDetector, "_validate_simulator_installed", lambda self, name: None
    )
    hr = create_parameter_project(tmp_path, monkeypatch)
    hr.add_files(
        str(Path(__file__).resolve().parents[2] / "tb" / "tb_verilog.v"),
        "version_lib",
        hdl_version=version,
        com_options=com_options,
    )
    hr._prepare_libraries()
    hr._setup_simulation_runner()
    hdlfile = hr._get_library_object("version_lib").get_hdlfile_list()[0]

    command = hr.runner._get_compile_call(hdlfile)
    assert command[1:command.index("-work")] == expected


@pytest.mark.parametrize(
    "version,options,simulator,message",
    [
        ("1995", None, "MODELSIM", "Unsupported Verilog version"),
        ("2005", None, "NVC", "not supported"),
        ("2001", ["-sv"], "MODELSIM", "conflicts with -sv"),
    ],
)
def test_verilog_version_invalid_selection(
    tmp_path, monkeypatch, version, options, simulator, message
):
    monkeypatch.setattr(
        SimulatorDetector, "_validate_simulator_installed", lambda self, name: None
    )
    hr = create_parameter_project(tmp_path, monkeypatch)
    hr.add_files(
        str(Path(__file__).resolve().parents[2] / "tb" / "tb_verilog.v"),
        "version_lib",
        hdl_version=version,
        com_options=options,
    )
    hr._prepare_libraries()
    hdlfile = hr._get_library_object("version_lib").get_hdlfile_list()[0]

    with pytest.raises(ValueError, match=message):
        hdlfile._get_com_options(simulator)


@pytest.mark.modelsim
@pytest.mark.skipif(shutil.which("vsim") is None, reason="Modelsim not installed")
@pytest.mark.parametrize("version", ["2001", "2005"])
def test_verilog_version_simulation(tmp_path, monkeypatch, version):
    testbench = tmp_path / "tb_version.v"
    testbench.write_text(
        "// HDLRegression:tb\n"
        'module tb_version #(parameter GC_TESTCASE = "DEFAULT");\n'
        "    wire value;\n"
        "    assign value = 1'b1;\n"
        "    initial begin\n"
        '        if (GC_TESTCASE == "check") begin\n'
        "            #1;\n"
        f'            if (value) $display("PASS VERILOG {version}");\n'
        "        end\n"
        "    end\n"
        "endmodule\n"
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", [sys.argv[0]])
    hr = HDLRegression(simulator="modelsim")
    hr.settings.set_sim_path(str(tmp_path))
    hr.settings.set_script_path(str(tmp_path))
    hr.add_files(str(testbench), "version_lib", hdl_version=version)
    hr.set_result_check_string(f"PASS VERILOG {version}")

    assert hr.start() == 0
    passed, failed, not_run = hr.get_results()
    assert len(passed) == 1
    assert not failed
    assert not not_run


def create_verilog_parameter_suite(tmp_path, monkeypatch, sequencer=True):
    testbench = tmp_path / "parameter_suite.v"
    testbench.write_text(
        "// HDLRegression:tb\n"
        "module parameter_suite #(\n"
        '    parameter GC_TESTCASE = "DEFAULT",\n'
        "    parameter GC_DATA_WIDTH = 1,\n"
        "    parameter GC_FFT_LENGTH = 2\n"
        ");\n"
        "    initial begin\n"
        + (
            '        if (GC_TESTCASE == "TC_RANDOM_PADDING") begin end\n'
            '        else if (GC_TESTCASE == "TC_ILLEGAL_SIZE") begin end\n'
            if sequencer else ""
        )
        + '        $display("PASS WIDTH=%0d LENGTH=%0d", GC_DATA_WIDTH, GC_FFT_LENGTH);\n'
        "    end\n"
        "endmodule\n"
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", [sys.argv[0]])
    hr = HDLRegression(simulator="modelsim")
    hr.settings.set_sim_path(str(tmp_path))
    hr.settings.set_script_path(str(tmp_path))
    hr.add_files(str(testbench), "verilog_lib")
    return hr


@pytest.mark.parametrize(
    "selection", ["explicit", "automatic", "mixed", "no_sequencer", "defaults"]
)
def test_verilog_parameter_combinations(tmp_path, monkeypatch, selection):
    monkeypatch.setattr(
        SimulatorDetector, "_validate_simulator_installed", lambda self, name: None
    )
    hr = create_verilog_parameter_suite(
        tmp_path, monkeypatch, sequencer=selection in ("explicit", "automatic", "mixed")
    )
    combinations = [(8, 8), (32, 64), (320, 120)]
    expected = []
    if selection == "defaults":
        expected = [""]
    else:
        for width, length in combinations:
            parameters = ["GC_DATA_WIDTH", width, "GC_FFT_LENGTH", length]
            if selection == "explicit":
                parameters = ["GC_TESTCASE", "TC_RANDOM_PADDING"] + parameters
            hr.add_generics(entity="parameter_suite", generics=parameters)
        if selection == "explicit":
            hr.add_generics(
                entity="parameter_suite", generics=["GC_TESTCASE", "TC_ILLEGAL_SIZE"]
            )
            expected = [
                f"-gGC_TESTCASE=TC_RANDOM_PADDING -gGC_DATA_WIDTH={width} -gGC_FFT_LENGTH={length}"
                for width, length in combinations
            ] + ["-gGC_TESTCASE=TC_ILLEGAL_SIZE"]
        elif selection in ("automatic", "mixed"):
            expected = [
                f"-gGC_TESTCASE={testcase} -gGC_DATA_WIDTH={width} -gGC_FFT_LENGTH={length}"
                for testcase in ("TC_RANDOM_PADDING", "TC_ILLEGAL_SIZE")
                for width, length in combinations
            ]
            if selection == "mixed":
                hr.add_generics(
                    entity="parameter_suite", generics=["GC_TESTCASE", "TC_ILLEGAL_SIZE"]
                )
                expected.append("-gGC_TESTCASE=TC_ILLEGAL_SIZE")
        else:
            expected = [
                f"-gGC_DATA_WIDTH={width} -gGC_FFT_LENGTH={length}"
                for width, length in combinations
            ]

    hr._prepare_libraries()
    hr._setup_simulation_runner()
    builder = hr.runner.testbuilder
    builder.build_tb_module_list()
    builder.build_list_of_tests_to_run([])
    tests = builder.get_list_of_tests_to_run()

    assert sorted(test.get_gc_str() for test in tests) == sorted(expected)
    paths = [test.get_test_path() for test in tests]
    assert len(set(paths)) == len(tests), "Each parameter combination needs its own output"
    ini = tmp_path / "modelsim.ini"
    ini.touch()
    monkeypatch.setattr(hr.runner, "_get_modelsim_ini_path", lambda: str(ini))
    for test in tests:
        arguments = test.get_gc_str()
        test.set_folder_to_name_mapping("verilog_lib.parameter_suite")
        mapping = test.get_folder_to_name_mapping()
        terminal = hr.runner._create_terminal_test_info_output_string(
            test, "verilog_lib.parameter_suite"
        )
        Path(test.get_test_path()).mkdir(parents=True, exist_ok=True)
        hr.runner._write_run_do_file(test, test.get_gc_str(), "verilog_lib.parameter_suite")
        run_do = (Path(test.get_test_path()) / "run.do").read_text()
        for argument in arguments.split():
            assert argument in run_do
            assert argument[2:] in mapping
            if not argument.startswith("-gGC_TESTCASE="):
                assert argument[2:] in terminal
    hr.runner._write_test_mapping(tests)
    mapping_file = Path(hr.settings.get_test_path()) / "test_mapping.csv"
    assert mapping_file.read_text() == "".join(
        test.get_folder_to_name_mapping() for test in tests
    )


@pytest.mark.modelsim
@pytest.mark.skipif(shutil.which("vsim") is None, reason="Modelsim not installed")
def test_verilog_multiple_parameter_runs(tmp_path, monkeypatch):
    hr = create_verilog_parameter_suite(tmp_path, monkeypatch)
    for width, length in [(8, 8), (32, 64), (320, 120)]:
        hr.add_generics(
            entity="parameter_suite",
            generics=[
                "GC_TESTCASE", "TC_RANDOM_PADDING",
                "GC_DATA_WIDTH", width, "GC_FFT_LENGTH", length,
            ],
        )
    hr.set_result_check_string("PASS WIDTH=")

    assert hr.start(threading=2) == 0
    passed, failed, not_run = hr.get_results()
    assert len(passed) == 3
    assert not failed
    assert not not_run
    outputs = [test.get_output() for test in hr.runner.get_test_list()]
    for width, length in [(8, 8), (32, 64), (320, 120)]:
        assert sum(f"PASS WIDTH={width} LENGTH={length}" in output for output in outputs) == 1


def test_verilog_parameter_name_case(tmp_path, monkeypatch):
    monkeypatch.setattr(
        SimulatorDetector, "_validate_simulator_installed", lambda self, name: None
    )
    hr = create_verilog_parameter_suite(tmp_path, monkeypatch, sequencer=False)
    testbench = tmp_path / "parameter_suite.v"
    testbench.write_text(
        testbench.read_text()
        .replace("GC_DATA_WIDTH", "dataWidth")
        .replace("GC_FFT_LENGTH", "fftLength")
    )
    hr.add_generics(
        entity="parameter_suite", generics=["dataWidth", 32, "fftLength", 64]
    )
    hr._prepare_libraries()
    builder = RegressionTestBuilder(hr)
    builder.build_tb_module_list()
    builder.build_list_of_tests_to_run([])
    tests = builder.get_list_of_tests_to_run()

    assert len(tests) == 1
    assert tests[0].get_gc_str() == "-gdataWidth=32 -gfftLength=64"
