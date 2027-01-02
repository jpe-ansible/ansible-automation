# Changelog

## [0.12.0](https://github.com/jpe-ansible/ansible-automation/compare/v0.11.2...v0.12.0) (2027-01-02)


### Features

* **hatchet:** approve a task of the work loop with a Slack click ([#54](https://github.com/jpe-ansible/ansible-automation/issues/54)) ([02a6c92](https://github.com/jpe-ansible/ansible-automation/commit/02a6c92ca861432e8b475430b9e1b0d81905ad34))

## [0.11.2](https://github.com/jpe-ansible/ansible-automation/compare/v0.11.1...v0.11.2) (2027-01-02)


### Bug Fixes

* **hatchet:** deploy the security area with the sign-in baseline job ([#52](https://github.com/jpe-ansible/ansible-automation/issues/52)) ([1af0ae9](https://github.com/jpe-ansible/ansible-automation/commit/1af0ae95bb7e4fdc30231aad60bdda141765eb02))

## [0.11.1](https://github.com/jpe-ansible/ansible-automation/compare/v0.11.0...v0.11.1) (2027-01-02)


### Performance Improvements

* **site:** read no secrets in a baseline-only run ([#50](https://github.com/jpe-ansible/ansible-automation/issues/50)) ([96bd2fb](https://github.com/jpe-ansible/ansible-automation/commit/96bd2fbec22df5b016bc35af9c38f993a806713c))

## [0.11.0](https://github.com/jpe-ansible/ansible-automation/compare/v0.10.0...v0.11.0) (2027-01-02)


### Features

* **hatchet:** describe the eleven areas of the work loop ([#48](https://github.com/jpe-ansible/ansible-automation/issues/48)) ([ffb6153](https://github.com/jpe-ansible/ansible-automation/commit/ffb61535f05312c974e647f1f9af9d20cad965c5))

## [0.10.0](https://github.com/jpe-ansible/ansible-automation/compare/v0.9.0...v0.10.0) (2027-01-02)


### Features

* **dify:** import a fixed list of catalog agents ([#46](https://github.com/jpe-ansible/ansible-automation/issues/46)) ([ac87bb6](https://github.com/jpe-ansible/ansible-automation/commit/ac87bb63d1477da846c9fddf8285dcbe44f41daa))

## [0.9.0](https://github.com/jpe-ansible/ansible-automation/compare/v0.8.0...v0.9.0) (2026-12-31)


### Features

* **baseline:** cover the remaining automation guests ([#40](https://github.com/jpe-ansible/ansible-automation/issues/40)) ([bde6413](https://github.com/jpe-ansible/ansible-automation/commit/bde6413cfa94b36b0e5650857e70bfa16bb6edf0))

## [0.8.0](https://github.com/jpe-ansible/ansible-automation/compare/v0.7.1...v0.8.0) (2026-12-30)


### Features

* **n8n:** deploy n8n with the maintained role ([#36](https://github.com/jpe-ansible/ansible-automation/issues/36)) ([e19660a](https://github.com/jpe-ansible/ansible-automation/commit/e19660a0a0cde91b98b569cbfce13d1b279ec10a))


### Bug Fixes

* **ansible:** read host facts in every run ([#43](https://github.com/jpe-ansible/ansible-automation/issues/43)) ([f91c279](https://github.com/jpe-ansible/ansible-automation/commit/f91c279f9a266d39ed948022dc01964853691dab))
* **n8n:** pin the container image by its digest ([#42](https://github.com/jpe-ansible/ansible-automation/issues/42)) ([6879a2c](https://github.com/jpe-ansible/ansible-automation/commit/6879a2cfc059ee64b7b7e3f10bd1581e7da5e7c4))
* **n8n:** remove the question rounds workflow ([#44](https://github.com/jpe-ansible/ansible-automation/issues/44)) ([ddcf2ad](https://github.com/jpe-ansible/ansible-automation/commit/ddcf2adada7744b54023e672a048c84b6d84fc63))

## [0.7.1](https://github.com/jpe-ansible/ansible-automation/compare/v0.7.0...v0.7.1) (2026-12-29)


### Bug Fixes

* **dify:** give the Dify play the model registry it reads ([#38](https://github.com/jpe-ansible/ansible-automation/issues/38)) ([5371f96](https://github.com/jpe-ansible/ansible-automation/commit/5371f96452d22231a24b10d1d7fd675eb08c31f1))

## [0.7.0](https://github.com/jpe-ansible/ansible-automation/compare/v0.6.1...v0.7.0) (2026-12-29)


### Features

* **n8n:** read the owner password from OpenBao ([#31](https://github.com/jpe-ansible/ansible-automation/issues/31)) ([8b44a91](https://github.com/jpe-ansible/ansible-automation/commit/8b44a91024de9ba5363e9612f3d8f229e8270f01))
* **n8n:** start the question rounds with an hourly post ([#29](https://github.com/jpe-ansible/ansible-automation/issues/29)) ([bf92358](https://github.com/jpe-ansible/ansible-automation/commit/bf9235832da010caa26fcd6a1c55811c1bb1811d))
* upgrade the packages of our guests with their own playbook ([#33](https://github.com/jpe-ansible/ansible-automation/issues/33)) ([31d5356](https://github.com/jpe-ansible/ansible-automation/commit/31d5356b445425869370c3f9c0956a8a2bd86b57))

## [0.6.1](https://github.com/jpe-ansible/ansible-automation/compare/v0.6.0...v0.6.1) (2026-12-28)


### Bug Fixes

* declare the lifetime of the seed writer's token ([#27](https://github.com/jpe-ansible/ansible-automation/issues/27)) ([6911877](https://github.com/jpe-ansible/ansible-automation/commit/6911877d2729ba5bb96ffef045ad434d21ae00fe))

## [0.6.0](https://github.com/jpe-ansible/ansible-automation/compare/v0.5.1...v0.6.0) (2026-12-28)


### Features

* deploy Langflow and the Sim evaluation ([#25](https://github.com/jpe-ansible/ansible-automation/issues/25)) ([514a9da](https://github.com/jpe-ansible/ansible-automation/commit/514a9daf79ff037ee7defff79227e46eb0421010))

## [0.5.1](https://github.com/jpe-ansible/ansible-automation/compare/v0.5.0...v0.5.1) (2026-12-28)


### Bug Fixes

* **hatchet:** declare the parallel limit of the fan-out jobs ([#23](https://github.com/jpe-ansible/ansible-automation/issues/23)) ([096470c](https://github.com/jpe-ansible/ansible-automation/commit/096470c2ebfc29ed9026501f6217f19d20daf1a1))

## [0.5.0](https://github.com/jpe-ansible/ansible-automation/compare/v0.4.0...v0.5.0) (2026-12-27)


### Features

* **n8n:** send public calls through the VPN exit ([#19](https://github.com/jpe-ansible/ansible-automation/issues/19)) ([9bd0c90](https://github.com/jpe-ansible/ansible-automation/commit/9bd0c9040cad2adb25ca16538c3899903930d6dd))

## [0.4.0](https://github.com/jpe-ansible/ansible-automation/compare/v0.3.0...v0.4.0) (2026-12-27)


### Features

* post new feed items to Slack every five minutes ([#14](https://github.com/jpe-ansible/ansible-automation/issues/14)) ([83c7be9](https://github.com/jpe-ansible/ansible-automation/commit/83c7be998e78393388d0779225307d72c4640ff7))

## [0.3.0](https://github.com/jpe-ansible/ansible-automation/compare/v0.2.1...v0.3.0) (2026-12-27)


### Features

* **automation:** deploy a standalone VPN exit ([#15](https://github.com/jpe-ansible/ansible-automation/issues/15)) ([9847c93](https://github.com/jpe-ansible/ansible-automation/commit/9847c933cdde5d2cb9039911ddc1866eda1a4dcd))
* **searxng:** add search-service play ([#13](https://github.com/jpe-ansible/ansible-automation/issues/13)) ([1b6b0e6](https://github.com/jpe-ansible/ansible-automation/commit/1b6b0e6c9e00f0e792552255a1c76df84baf214d))

## [0.2.1](https://github.com/jpe-ansible/ansible-automation/compare/v0.2.0...v0.2.1) (2026-12-26)


### Bug Fixes

* **playbooks:** read the settings document without sudo on the runner ([#10](https://github.com/jpe-ansible/ansible-automation/issues/10)) ([9f51508](https://github.com/jpe-ansible/ansible-automation/commit/9f51508c392404262eabd53474173ad8baabe560))

## [0.2.0](https://github.com/jpe-ansible/ansible-automation/compare/v0.1.1...v0.2.0) (2026-12-25)


### Features

* **inventory:** hold the values that the collection roles read from the environment ([#8](https://github.com/jpe-ansible/ansible-automation/issues/8)) ([216cb74](https://github.com/jpe-ansible/ansible-automation/commit/216cb74eb80adad0e022225fb89e45f9cf6e52d5))

## [0.1.1](https://github.com/jpe-ansible/ansible-automation/compare/v0.1.0...v0.1.1) (2026-12-25)


### Bug Fixes

* **hatchet_docker:** run one coding job at a time ([#5](https://github.com/jpe-ansible/ansible-automation/issues/5)) ([8963ad3](https://github.com/jpe-ansible/ansible-automation/commit/8963ad3f8f4bf188be2dd8ad06b76cf9e8381a71))

## 0.1.0 (2026-12-25)


### Features

* render every value in the checks and read live placement in the kill test ([#3](https://github.com/jpe-ansible/ansible-automation/issues/3)) ([a514882](https://github.com/jpe-ansible/ansible-automation/commit/a514882b5838e524d33ad9c689a6c930570677a5))
