---
title: Next.js · React 컨벤션
status: ready   # draft | ready — ready 만 공개된다
---

# Next.js · React 컨벤션

## 요약

Next.js·React 로 웹 화면을 만드는 사람이 컴포넌트를 어느 층에 두고 상태를 어디에 둘지 찾아보는 페이지입니다. Next.js·React 웹 프론트엔드는 프로필 `frontend.next-web` 을 씁니다. 실제 프로젝트에서 검사기를 돌린 기록이 있는 active 프로필입니다. 화면 코드는 여덟 층(Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell)으로 나누고, 라우트에서 화면까지 한 방향으로만 흐르게 합니다: route file → `Section` → `View` → Primitive.

가장 중요한 규칙은 상태의 자리입니다. `Section`(Feature Block)이 자기 use case 상태의 소유자이고, 서버 상태 훅(DataState)을 직접 부르는 것도 Section 입니다. `View`(Semantic Component)는 props 만 받아 그리고, route file 은 params 해석·인증 가드·metadata·서버 측 미리 받기·Section 배치만 합니다.

레이어 방향은 dependency-cruiser 가 CI 에서 막고, 정적 분석으로 잡을 수 없는 것(인라인 query key, 디자인 속성의 raw 값 같은 것)은 diff 규칙이 **새로 더한 줄만** 검사해 막습니다. 전체 규칙은 [React 컨벤션](../../../../profiles/frontend.next-web/docs/ko/frontend-react.md), [Next.js 컨벤션](../../../../profiles/frontend.next-web/docs/ko/frontend-next.md), [웹 레이어 설명](../../../../core/docs/ko/architecture/frontend-web.md)에 있습니다.

## 표

층마다 참조할 수 있는 층은 다음과 같습니다. 표 밖의 참조는 금지입니다.

| 층 | 참조할 수 있는 층 |
|---|---|
| Foundation | 없음 |
| Contract | Foundation |
| DataState | Foundation, Contract |
| Primitive UI | Foundation |
| Semantic Component | Foundation, Contract, Primitive UI |
| Feature Block | Foundation, Contract, DataState, Primitive UI, Semantic Component |
| Route Surface | Foundation, Contract, DataState(서버 측 미리 받기만), Feature Block, App Shell |
| App Shell | Foundation, Contract, DataState, Primitive UI, Semantic Component |

컴포넌트 이름의 접미가 층을 말합니다.

| 접미 | 층 | DataState 호출 | 라우터 훅 |
|---|---|---|---|
| route file, `{Route}Page` | Route Surface | 서버 측 미리 받기만 | 허용 |
| `{UseCase}Section` | Feature Block | 허용 | 금지 — Page 가 넘겨 준다 |
| `{UseCase}Panel` · `Dialog` · `Table` | Feature Block | 허용 | 금지 |
| `{Domain}{Purpose}View` | Semantic Component | 금지 | 금지 |
| Primitive 컴포넌트 | Primitive UI | 금지 | 금지 |

## 보충

**서버 컴포넌트와 클라이언트 컴포넌트.** App Router 에서 `page.tsx` 와 `layout.tsx` 는 서버 컴포넌트이고, 상태와 효과를 가진 `Section`·`View` 는 `'use client'` 로 표시한 클라이언트 컴포넌트입니다. `'use client'` 를 어디에 두느냐가 그 아래 트리가 상태를 가질 수 있는지를 정하므로, 경계는 Route Surface 와 Feature Block 사이에 둡니다. 서버 액션은 DataState 의 전송 수단으로 봅니다([Next.js 문서](https://nextjs.org/docs/app/getting-started/server-and-client-components)).

**`page.tsx` 에서 미리 받기.** Route Surface 는 데이터를 직접 쓰지 않지만, 서버에서 미리 받아 두는 것은 허용합니다. 키 팩토리와 DataState 의 조회 옵션으로 `queryClient.prefetchQuery(...)` 를 부르고 결과를 `HydrationBoundary` 로 넘기면, Section 의 같은 조회 훅이 그 캐시를 이어받습니다([TanStack Query 문서](https://tanstack.com/query/latest/docs/framework/react/guides/advanced-ssr)). 변경 호출과 클라이언트 훅은 계속 금지입니다. route 파일 안의 클라이언트 조회·변경 훅은 diff 규칙(`no-client-datastate-in-route`)이 새 줄에서 잡습니다.

**금지된 접미와 훅 이름.** `Container`·`Block`·`Partial` 접미는 쓰지 않고 `Section` 을 씁니다. 서버 상태 훅은 `use{Entity}Query`·`use{Entity}{Action}Mutation` 모양이고, `useFetch`·`useGet`·`usePost`·`usePut`·`usePatch`·`useDelete` 처럼 HTTP 동사로 시작하는 이름은 쓰지 않습니다. HTTP 동사는 전송 계층의 말이기 때문입니다.

**Props 이름.** [React 이벤트 관례](https://react.dev/learn/responding-to-events)를 바탕으로, prop 이름만 보고 누가 상태를 소유하는지, 어느 방향으로 흐르는지, 값인지 행위인지를 알 수 있게 짓습니다. 부모가 소유한 값은 접두 없는 명사(`selectedIds`), 변경 요청은 `on{State}Change`, 이벤트는 `on{Event}`, 여러 자식이 함께 쓰는 값과 변경 쌍은 `{state}Control` 묶음입니다. setter 를 그대로 넘기는 `set*` prop 은 쓰지 않습니다. 컴포넌트 안의 핸들러 이름은 `handle{Event}` 로, 자식에 넘기는 prop 이름(`on{Event}`)과 구별합니다.

**Section 안에 두는 것.** 지역 상태, 효과, 그 Section 만 쓰는 훅은 Section 안에 둡니다. 훅으로 빼는 것은 의무가 아닙니다. 밖으로 빼는 것은 서비스 호출(HTTP·저장소·외부 SDK)과, 둘 이상의 Section 이 쓰는 가공 로직뿐입니다.

**검사기.** 프로필의 집행 템플릿은 넷입니다. dependency-cruiser 설정(`depcruise-layers.cjs`, `depcruise-layers.core.cjs`)이 키트의 레이어 규칙을 읽어 층 사이 import 방향을 검사하고, 기존 위반이 많으면 기준선을 고정해 새 위반만 막을 수 있습니다(`--ignore-known`). diff 규칙 스크립트(`check-diff-rules.cjs`)는 레이어 규칙을 읽지 않고 자기 규칙 묶음(`diff-rules.json`)만 읽어 `git diff` 의 새 줄을 검사합니다. 처음부터 새 줄만 보므로 기준선이 필요 없습니다. 기존 폴더 구조를 쓰는 프로젝트는 레이어 지도 템플릿(`layer-map.yaml.template`)에서 시작해 경로를 역할로 분류합니다. 적용 순서는 [집행 템플릿 안내](../../../../profiles/frontend.next-web/enforcement/README.md)에 있습니다.

**diff 규칙이 잡는 것.** 기본 묶음은 HTTP 동사로 시작하는 훅 이름, 금지된 컴포넌트 접미, key 팩토리 파일 밖의 인라인 `queryKey`, mutation 훅 밖의 `invalidateQueries`, 간격·글자 크기·색 같은 디자인 속성의 raw 값, Foundation 밖의 팔레트 클래스, 기한이 지난 토큰 예외, 새 줄의 `any` 를 잡습니다. 실행 중에 계산되는 값에는 같은 줄이나 바로 윗줄에 `@strata:computed {이유}` 를, 한 번만 쓰는 디자인 값에는 `@strata:token-exception {이유} until YYYY-MM-DD` 를 붙입니다.

**Next 없이 React 를 쓸 때.** Vite 같은 도구로 React 화면을 만들어도 층과 이름 규칙은 그대로 씁니다. 빠지는 것은 Next 고유 부분(route file, 서버 컴포넌트, `page.tsx` 미리 받기)뿐이고, Route Surface 는 라우터 설정과 화면 진입 컴포넌트가 됩니다. dependency-cruiser 템플릿도 같은 방식으로 쓸 수 있습니다. 이런 화면을 위한 별도 프로필은 아직 없습니다.

**비교할 만한 구조.** 커뮤니티의 [Feature-Sliced Design](https://feature-sliced.design/)과 대응시키면 App Shell 은 app, Route Surface 는 pages, Feature Block 은 widgets 와 features, Semantic Component 는 entities 의 화면, DataState 는 entities·features 의 api 와 model, Primitive UI 는 shared/ui, Foundation 은 shared/lib·config 입니다. 다른 점은 자르는 방향입니다. FSD 는 모든 층을 도메인별로 자르고, 이 키트의 층은 도메인을 가로지르며 도메인 격리는 Feature Block 과 DataState 에서만 합니다.

**프로필이 기본으로 켜는 카드.** "파운데이션에서 앱 셸까지의 프론트엔드 레이어" 와 "디자인 값은 토큰과 변형에서 온다" 두 장이 should 로 들어갑니다.

**검사 결과를 기록하기.** 두 검사를 `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- pnpm depcruise:layers` 처럼 감싸면 실행마다 결과가 vault 에 남습니다. 자세한 것은 [기존 검사기 감싸기](../../guides/wrap-an-existing-checker.md)에 있습니다. 이 문서의 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었습니다. 두 값은 Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](../../getting-started/01-install.md)).
