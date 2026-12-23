# Initial engineering checks

On 16 September 2026 the APBRA-DEVOPS author ran GH-BOOTSTRAP-20260916-01 through the haseebulhaque connection at Haseeb’s request. The Linux environment used Python 3.13.5 with installed pinned packages.

- The local scope check passed and 33 tests passed on the original revision. Earlier attempts exposed a missing workflow directory, a wrong root path and ambiguous YAML quoting.
- Package hash resolution failed when PyPI DNS was unavailable. The local run did not verify a clean install.
- [Hosted run 35060527259](https://github.com/haseebulhaque/apbra/actions/runs/35060527259) passed installation, contract checks and tests at `4db9f538783e52bf17d85ad2d611d83a7932e978`.

The [public repository review](public-repository-review.md) covers later scanner work. Use [current controls](repository-controls.md) for new changes. These results establish neither independent approval nor live report delivery.
