<script lang="ts" module>
	export type EmitterEventDuel =
		| { type: 'duelPick' }
		| { type: 'duelHudShow' }
		| { type: 'duelHudHide' }
		| { type: 'duelTurn'; side: 'player' | 'opponent' }
		| { type: 'duelResultShow'; playerWins: boolean; amount: number };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';
	import { Container, Rectangle, Sprite, Text } from 'pixi-svelte';
	import { Button } from 'components-pixi';
	import { stateBet } from 'state-shared';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../game/context';
	import { INK, textStyle } from '../game/style';

	const context = getContext();
	const board = $derived(context.stateGameDerived.boardLayout());
	const duel = $derived(context.stateGame.duel);
	const stacked = $derived(context.stateLayoutDerived.isStacked());

	let picking = $state(false);
	let hud = $state(false);
	let result = $state<{ playerWins: boolean; amount: number } | null>(null);
	let resolvePick: (() => void) | undefined;
	const pop = new Tween(0);
	const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

	const TEAM = {
		nice: { emblem: 'niceEmblem', label: "Santa's Sleigh", tag: 'NICE', colour: INK.pine },
		naughty: { emblem: 'naughtyEmblem', label: "Krampus' Sack", tag: 'NAUGHTY', colour: INK.berry },
	} as const;
	const playerTeam = $derived(TEAM[duel.team]);
	const opponentTeam = $derived(TEAM[duel.team === 'nice' ? 'naughty' : 'nice']);

	const pick = (team: 'nice' | 'naughty') => {
		context.stateGame.duel.team = team;
		picking = false;
		resolvePick?.();
	};

	context.eventEmitter.subscribeOnMount({
		duelPick: async () => {
			picking = true;
			pop.set(0, { duration: 0 });
			pop.set(1, { duration: 300, easing: backOut });
			// Autoplay never waits on the pick: it keeps the default side.
			if (stateBet.autoSpinsCounter > 0) {
				await wait(900);
				pick(context.stateGame.duel.team);
				return;
			}
			await new Promise<void>((resolve) => (resolvePick = resolve));
		},
		duelHudShow: () => (hud = true),
		duelHudHide: () => (hud = false),
		duelTurn: async () => {
			await wait(stateBet.isTurbo ? 60 : 220);
		},
		duelResultShow: async (event) => {
			result = event;
			pop.set(0, { duration: 0 });
			await pop.set(1, { duration: 320, easing: backOut });
			await wait(stateBet.isTurbo ? 1000 : 2400);
			result = null;
		},
	});

	const money = (amount: number) => bookEventAmountToCurrencyString(amount);
	const panelW = $derived(board.width * 0.4);
	const panelH = $derived(stacked ? 70 : board.height * 0.17);
</script>

{#if hud}
	<!-- Score panels above the grid: you on the left, the opponent on the right. -->
	{#each [{ side: 'player', team: playerTeam, who: 'YOU' }, { side: 'opponent', team: opponentTeam, who: 'RIVAL' }] as p, i (p.side)}
		{@const active = duel.side === p.side}
		<Container
			x={stacked ? board.x + (i === 0 ? -1 : 1) * board.width * 0.25 : board.x + board.width / 2 + panelW * 0.62}
			y={stacked ? board.y - board.height / 2 - 150 : board.y - board.height * 0.18 + i * panelH * 1.25}
			alpha={active ? 1 : 0.55}
		>
			<Rectangle
				anchor={0.5}
				width={panelW}
				height={panelH}
				borderRadius={10}
				backgroundColor={p.team.colour}
				borderColor={active ? INK.gold : INK.ink}
				borderWidth={active ? 6 : 3}
			/>
			<Sprite key={p.team.emblem} anchor={0.5} x={-panelW * 0.38} width={panelH * 0.85} height={panelH * 0.85} />
			<Text anchor={{ x: 0, y: 0.5 }} x={-panelW * 0.24} y={-panelH * 0.2} text={p.who} style={textStyle(panelH * 0.22, INK.snow, 4)} />
			<Text
				anchor={{ x: 0, y: 0.5 }}
				x={-panelW * 0.24}
				y={panelH * 0.2}
				text={money(duel.totals[p.side as 'player' | 'opponent'])}
				style={textStyle(panelH * 0.3, INK.gold, 5)}
			/>
		</Container>
	{/each}
{/if}

{#if picking}
	<Rectangle x={-4000} y={-4000} width={9000} height={9000} backgroundColor={INK.ink} backgroundAlpha={0.7} />
	<Container x={board.x} y={board.y} scale={pop.current}>
		<Text anchor={0.5} y={-board.height * 0.42} text={`${duel.name}: Naughty vs Nice Duel`} style={textStyle(board.height * 0.075)} />
		<Text anchor={0.5} y={-board.height * 0.32} text="Pick your side. Higher total wins both rounds!" style={textStyle(board.height * 0.045, INK.gold, 4)} />
		{#each ['nice', 'naughty'] as const as team, i (team)}
			{@const t = TEAM[team]}
			<Button
				x={(i === 0 ? -1 : 1) * board.width * 0.24}
				y={board.height * 0.05}
				anchor={0.5}
				sizes={{ width: board.width * 0.42, height: board.height * 0.55 }}
				onpress={() => pick(team)}
			>
				{#snippet children({ center, hovered })}
					<Container x={center.x} y={center.y} scale={hovered ? 1.05 : 1}>
						<Rectangle anchor={0.5} width={board.width * 0.42} height={board.height * 0.55} borderRadius={14} backgroundColor={t.colour} borderColor={INK.snow} borderWidth={6} />
						<Sprite key={t.emblem} anchor={0.5} y={-board.height * 0.06} width={board.height * 0.32} height={board.height * 0.32} />
						<Text anchor={0.5} y={board.height * 0.17} text={t.label} style={textStyle(board.height * 0.05)} />
						<Text anchor={0.5} y={board.height * 0.23} text={t.tag} style={textStyle(board.height * 0.04, INK.gold, 4)} />
					</Container>
				{/snippet}
			</Button>
		{/each}
	</Container>
{/if}

{#if result}
	<Container x={board.x} y={board.y} scale={pop.current}>
		<Rectangle anchor={0.5} width={board.width * 0.9} height={board.height * 0.5} borderRadius={14} backgroundColor={result.playerWins ? INK.pine : INK.night} borderColor={INK.gold} borderWidth={8} />
		<Text anchor={0.5} y={-board.height * 0.12} text={result.playerWins ? `${playerTeam.tag} WINS!` : `${opponentTeam.tag} WINS`} style={textStyle(board.height * 0.1)} />
		<Text
			anchor={0.5}
			y={board.height * 0.04}
			text={`${money(duel.totals.player)}  vs  ${money(duel.totals.opponent)}`}
			style={textStyle(board.height * 0.05, INK.snow, 4)}
		/>
		<Text
			anchor={0.5}
			y={board.height * 0.14}
			text={result.playerWins ? `You take ${money(result.amount)}` : 'Better luck next Christmas'}
			style={textStyle(board.height * 0.06, INK.gold, 5)}
		/>
	</Container>
{/if}
