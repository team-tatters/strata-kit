---
title: SwiftUI 컨벤션
status: ready   # draft | ready — ready 만 공개된다
---

# SwiftUI 컨벤션

## 요약

SwiftUI 로 앱을 만드는 사람이 타입을 어느 층에 두고 상태를 어디에 둘지 찾아보는 페이지입니다. SwiftUI 앱은 프로필 `frontend.swiftui` 를 씁니다. 이 프로필은 active 입니다. 문서와 규칙, 검사기 템플릿이 있고, 그 프로필의 검사기를 실제 프로젝트에서 돌린 기록이 있다는 뜻입니다.

층은 웹과 같은 여덟 개(Foundation → … → App Shell)이고 참조 방향도 웹과 같습니다. 다른 점은 층을 정하는 기준입니다. Swift 에서는 디렉터리가 아니라 **파일이 담은 타입의 역할**로 층을 정하고, 파일은 옮기지 않은 채 `.strata/layer-map.yaml` 에서 역할로 분류합니다. 집행의 정본은 컴파일러입니다. 층을 로컬 SPM 패키지로 하나씩 올릴수록 경계가 `import` 로 드러나 컴파일러가 막고, 타입 참조 검사기(`check-swift-layers.py`)는 한 모듈 안의 파일 사이 방향만 맡습니다.

상태의 소유자는 Feature Block 입니다. Store 를 만들고 환경에 넣는 일은 App Shell 한 곳에서만 합니다. 이름은 Swift API Design Guidelines 를 따르고, 키트 기본 규칙과 부딪히면 Swift 관례가 이깁니다. 전체 규칙은 [SwiftUI 프로필 문서](../../../../profiles/frontend.swiftui/docs/ko/frontend-swiftui.md)와 [모바일 레이어 설명](../../../../core/docs/ko/architecture/frontend-mobile.md)에 있습니다.

## 표

층마다 Swift 에서 무엇인지는 다음과 같습니다.

| 층 | Swift 에서 | 표식 | 금지 |
|---|---|---|---|
| Foundation | 토큰 enum, 순수 `Shape`, 상수 | `enum {Name}Tokens`, `static let` 만 | 관찰 모델, I/O, 뷰 |
| Contract | `Codable` 모델, 화면 상태 값, 순수 계산 규칙, 포트 프로토콜 | 값 타입, `import Foundation` 만 | SwiftUI import, `ViewModel` 이라는 이름 |
| DataState | 메인 액터 상태 소유자와 I/O | `@MainActor @Observable final class {Name}Store`, `{Name}Repository` | 뷰 렌더링, 다른 도메인 Store 참조 |
| Primitive UI | 도메인을 모르는 디자인 시스템 뷰 | 별도 패키지의 `public struct {Name}: View` | 도메인 모델, Store |
| Semantic Component | props 만 받아 그리는 뷰 | `struct {Domain}{Purpose}View`, 환경 객체 없음 | Store 접근, Store 생성 |
| Feature Block | 화면 조각의 상태 소유자 | Store 를 쥐는 `struct {UseCase}View` | 형제 도메인 Feature 참조 |
| Route Surface | `TabView`·`NavigationStack` 진입점, 딥링크 해석 | `MainTabView`, `{Flow}Flow` | Store 생성과 참조 |
| App Shell | `@main`, 전역 Store 생성과 환경 주입 | `{Name}App`, `{Name}Shell` | 도메인 use case 로직 |

경계를 막는 사다리는 다음과 같습니다.

| 계층 | 맡는 것 | 강도 |
|---|---|---|
| 로컬 SPM 패키지 | Foundation·Contract·DataState·Primitive UI 를 앱에서 떼어 냄. 패키지 사이는 `dependencies:` 로 선언한 방향만 | 컴파일러 — 정본 |
| 타깃(앱·위젯·워치·테스트) | 타깃 사이 경계. 공유는 파일을 타깃에 더하는 것 | 컴파일러 |
| `check-swift-layers.py` | 한 모듈 안 파일 사이 방향, 도메인 격리, Feature 조립 방향, 타깃 공유 | CI 에서 실패 |
| `--style` 또는 SwiftLint 규칙 | 뷰의 `Color(hex:)`, hex 색 리터럴, 시스템 폰트의 새 유입(템플릿의 세 규칙) | CI 에서 실패, 새 줄 기준 권장 |
| 편집 훅 | git 작업 트리에서 바뀐 파일(`--changed`) | 종료 코드 2 로 에이전트에 알림 |

## 보충

**SPM 패키지 사다리.** 이미 있는 앱은 디자인 시스템(Foundation + Primitive UI) 패키지 하나로 시작해, Contract, DataState 순서로 패키지를 올립니다. 한 단계 올릴 때마다 그 경계는 `import` 에 드러나고, 검사기의 몫은 앱 타깃 안쪽(Semantic → Feature → Route → Shell)으로 줄어듭니다. 패키지 관리는 SPM 하나로 하고, 프로젝트 파일은 손으로 고치지 않고 XcodeGen `project.yml`(또는 Tuist)에서 만듭니다. 타깃 그래프가 텍스트로 리뷰되어야 층과 타깃에 관한 결정이 PR 에 드러나기 때문입니다.

**상태 소유.** 환경 주입도 참조입니다. `@Environment(TodoStore.self) var store`(또는 `@EnvironmentObject var store: TodoStore`)가 있는 파일은 `TodoStore` 를 참조한 것이므로, Semantic Component 에는 환경 객체가 없어야 합니다. `@State`(또는 `@StateObject`)로 Store 를 만드는 것은 소유입니다. 전역 Store 는 App Shell 에서, 화면에 한정된 상태는 Feature Block 에서만 만듭니다. Route Surface 가 Store 를 만들면 위반입니다. Feature 는 같은 도메인 트리의 부모에서 자식으로만 조립하고(`today` → `today/mood`), 형제가 함께 쓰는 조각은 Semantic Component 로 내립니다.

**관찰 모델.** 배포 대상이 iOS 17·macOS 14·watchOS 10 이상이면 `@MainActor` + `@Observable` 이 기본입니다([Apple 이전 안내](https://developer.apple.com/documentation/swiftui/migrating-from-the-observable-object-protocol-to-the-observable-macro)). 그보다 낮은 대상을 지원하면 `ObservableObject` + `@Published` 를 씁니다. 두 모델은 프로퍼티 래퍼와 갱신 단위가 달라서 한 프로젝트에서는 하나만 쓰고, 프로젝트가 다른 쪽으로 정했으면 그 결정을 프로젝트 제약으로 남겨 키트 기본보다 우선하게 합니다. 예를 들어 대상 OS 를 올리기 전까지 `ObservableObject` 로 통일하기로 한 앱은 그 결정이 기준입니다.

**동시성.** 뷰가 만지는 Store 는 모두 `@MainActor` 입니다. 목표 상태는 I/O 를 `actor {Name}Repository` 로 격리한 뒤 결과를 메인 액터의 Store 로 되돌리고, 모델 구조체를 `Sendable` 로 맞추는 것입니다. 지금 이 프로필을 쓰는 앱이 이미 그렇게 되어 있다는 뜻은 아닙니다. Swift 6 의 엄격한 동시성 검사는 한 번에 켜지 않고 `SWIFT_STRICT_CONCURRENCY = targeted` → `complete` → 언어 모드 6 순서로 켭니다([Swift 6 도입 안내](https://developer.apple.com/documentation/swift/adoptingswift6)).

**이름.** [Swift API Design Guidelines](https://www.swift.org/documentation/api-design-guidelines/)를 따르며, 키트 기본과 다른 곳이 있습니다. enum case 와 상수는 `UPPER_SNAKE` 가 아니라 lowerCamelCase(`static let graceDays`)입니다. 화면 상태 값은 `{Name}UiState`, 상태 소유자는 `{Name}Store` 이며, 모바일에서 ViewModel 은 상태 소유자를 뜻하므로 값 타입에 그 이름을 쓰지 않습니다. `Manager`·`Helper`·`Impl` 접미는 쓰지 않습니다. 파일 이름은 담고 있는 최상위 타입과 같게 합니다.

**토큰.** 토큰의 정본은 저장소의 `tokens.json` 이고, Swift 토큰 파일은 그 생성물입니다. 뷰에서는 hex 색, 시스템 폰트, raw 수치를 쓰지 않고 alias 이름만 씁니다. 임시 값은 `/// @strata:token-exception {이유} until YYYY-MM-DD` 로 기한을 붙입니다.

**도입 순서.** 프로필의 `layer-map.yaml.template` 으로 `.strata/layer-map.yaml` 을 만들고(`variant: mobile`), `check-swift-layers.py --summary` 로 분류되지 않은 파일을 0 으로 만든 뒤, `--all` 로 위반을 봅니다. 위반은 지금 고칠 것, 결정과 함께 예외로 둘 것, `--write-baseline` 으로 고정하고 새 것만 막을 것으로 나눕니다. CI 에는 `--all --style --ignore-known` 을 겁니다. 템플릿 목록은 [집행 템플릿 안내](../../../../profiles/frontend.swiftui/enforcement/README.md)에 있습니다.

**프로필이 기본으로 켜는 카드.** "파운데이션에서 앱 셸까지의 프론트엔드 레이어" 와 "디자인 값은 토큰과 변형에서 온다" 두 장이 should 로 들어갑니다.

**마커.** `///` 문서 주석에 남깁니다: `/// @strata:layer Contract`. 마커가 무엇인지는 [레이어와 이름](../../concepts/layers-and-naming.md)에서 설명합니다.
