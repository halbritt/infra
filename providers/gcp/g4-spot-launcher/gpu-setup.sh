set -eo pipefail
sudo cloud-init status --wait >/dev/null
if ! nvidia-smi -L 2>/dev/null | grep -q 'RTX PRO 6000'; then
    sudo apt-get -o Acquire::Retries=3 update -qq
    kernel=$(uname -r)
    driver=$(apt-cache pkgnames | sed -nE "s/^linux-modules-nvidia-([0-9]+)-server-open-${kernel}$/\1/p" | sort -n | tail -1)
    if [[ -n $driver ]]; then
        modules="linux-modules-nvidia-$driver-server-open-$kernel"
    else
        driver=$(apt-cache pkgnames | sed -nE 's/^nvidia-headless-([0-9]+)-server-open$/\1/p' | sort -n | tail -1)
        test -n "$driver"
        sudo apt-get install -y "linux-headers-$kernel"
        modules="nvidia-headless-$driver-server-open"
    fi
    sudo env DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=3 install -y \
        "$modules" "nvidia-utils-$driver-server" "libnvidia-compute-$driver-server"
    sudo modprobe nvidia
fi
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
nvidia-smi -L | grep -q 'RTX PRO 6000'
python3 - <<'PY'
import ctypes as c

cuda = c.CDLL("libcuda.so.1")
def call(name, *args):
    status = getattr(cuda, name)(*args)
    if status:
        error = c.c_char_p()
        cuda.cuGetErrorString(status, c.byref(error))
        raise RuntimeError(f"{name}: {status} {error.value}")

call("cuInit", 0)
device = c.c_int()
call("cuDeviceGet", c.byref(device), 0)
context = c.c_void_p()
call("cuDevicePrimaryCtxRetain", c.byref(context), device)
call("cuCtxSetCurrent", context)
module = c.c_void_p()
ptx = b""".version 7.0
.target sm_70
.address_size 64
.visible .entry write_result(.param .u64 addr) {
    .reg .u64 %rd1;
    .reg .u32 %r1;
    ld.param.u64 %rd1, [addr];
    mov.u32 %r1, 42;
    st.global.u32 [%rd1], %r1;
    ret;
}
"""
call("cuModuleLoadData", c.byref(module), c.c_char_p(ptx))
kernel = c.c_void_p()
call("cuModuleGetFunction", c.byref(kernel), module, b"write_result")
buf = c.c_uint64()
call("cuMemAlloc_v2", c.byref(buf), c.c_size_t(4))
params = (c.c_void_p * 1)(c.cast(c.byref(buf), c.c_void_p))
call("cuLaunchKernel", kernel, 1, 1, 1, 1, 1, 1, 0, None, params, None)
call("cuCtxSynchronize")
out = c.c_uint32()
call("cuMemcpyDtoH_v2", c.byref(out), buf, c.c_size_t(4))
assert out.value == 42, out.value
print("CUDA kernel returned", out.value)
call("cuMemFree_v2", buf)
call("cuModuleUnload", module)
call("cuDevicePrimaryCtxRelease_v2", device)
PY
