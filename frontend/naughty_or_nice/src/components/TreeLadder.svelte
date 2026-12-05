<script lang="ts" module>
	export type EmitterEventLadder = { type: 'ladderShow' } | { type: 'ladderHide' };
</script>

<script lang="ts">
	import _ from 'lodash';
	import { Container, Circle, Rectangle, Sprite, Text } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { LADDER_VALUES, PRESENTS_PER_LEVEL } from '../game/stateGame.svelte';
	import { INK, textStyle } from '../game/style';

	const context = getContext();
	const board = $derived(context.stateGameDerived.boardLayout());
	const stacked = $derived(context.stateLayoutDerived.isStacked());

	let show = $state(false);
	context.eventEmitter.subscribeOnMount({
		ladderShow: () => (show = true),
		ladderHide: () => (show = false),
	});

	// In a duel the ladder follows whichever side owns the board.
	const ladder = $derived(
		context.stateGame.ladder[context.stateGame.duel.active ? context.stateGame.duel.side : 'player'],
	);

	// The tree stands left of the grid; on portrait screens it sits above the grid, smaller.
	const treeHeight = $derived(stacked ? board.height * 0.55 : board.height * 0.74);
	const treeWidth = $derived(treeHeight * 0.83); // tree art is 845x1024
	const centre = $derived(
		stacked
			? { x: board.x - board.width * 0.3, y: board.y - board.height / 2 - treeHeight * 0.62 }
			: { x: board.x - board.width * 0.75 - treeWidth * 0.42, y: board.y + board.height * 0.08 },
	);

	// Six tiers, bottom (10x) to top (500x star).
	const tiers = $derived(
		_.range(1, LADDER_VALUES.length).map((level) => {
			const t = (level - 1) / (LADDER_VALUES.length - 2); // 0 bottom .. 1 top
			return {
				level,
				value: LADDER_VALUES[level],
				x: 0,
				y: treeHeight * (0.3 - t * 0.68),
			};
		}),
	);
	const fontSize = $derived(Math.max(treeHeight * 0.05, 17));

	// Portrait: no room for the tree, so the tiers become one horizontal strip above the grid.
	const stripFont = 20;
	const chipW = stripFont * 4.2;
	const stripY = $derived(board.y - board.height / 2 - 255);
</script>

{#if show && stacked}
	<Container x={board.x} y={stripY}>
		{#each tiers as tier, i (tier.level)}
			{@const reached = ladder.level >= tier.level}
			{@const current = ladder.level === tier.level}
			<Container x={(i - (tiers.length - 1) / 2) * chipW * 1.12}>
				<Rectangle
					anchor={0.5}
					width={chipW}
					height={stripFont * 1.8}
					borderRadius={stripFont * 0.9}
					backgroundColor={reached ? INK.gold : INK.ink}
					backgroundAlpha={reached ? 1 : 0.75}
					borderColor={current ? INK.snow : INK.ink}
					borderWidth={current ? 4 : 2}
				/>
				<Text anchor={0.5} text={`${tier.value}x`} style={textStyle(stripFont, reached ? INK.ink : INK.snow, 0)} />
			</Container>
		{/each}
		<Container y={stripFont * 2.1}>
			<Text
				anchor={{ x: 1, y: 0.5 }}
				x={-stripFont * 0.8}
				text={ladder.minimum ? `MIN ${ladder.minimum}x` : 'NO MINIMUM'}
				style={textStyle(stripFont * 0.9, INK.snow, 4)}
			/>
			{#each _.range(PRESENTS_PER_LEVEL) as i (i)}
				<Circle
					x={stripFont * 0.8 + i * stripFont * 1.4}
					anchor={{ x: 0, y: 0.5 }}
					diameter={stripFont * 1.05}
					backgroundColor={i < ladder.meter % PRESENTS_PER_LEVEL || ladder.maxed ? INK.berry : INK.ink}
					borderColor={INK.snow}
					borderWidth={3}
				/>
			{/each}
		</Container>
	</Container>
{:else if show}
	<Container x={centre.x} y={centre.y}>
		<Sprite key="tree" anchor={0.5} width={treeWidth} height={treeHeight} />

		{#each tiers as tier (tier.level)}
			{@const reached = ladder.level >= tier.level}
			{@const current = ladder.level === tier.level}
			<Container x={tier.x} y={tier.y}>
				<Rectangle
					anchor={0.5}
					width={fontSize * 4.2}
					height={fontSize * 1.7}
					borderRadius={fontSize * 0.85}
					backgroundColor={reached ? INK.gold : INK.ink}
					backgroundAlpha={reached ? 1 : 0.7}
					borderColor={current ? INK.snow : INK.ink}
					borderWidth={current ? 4 : 2}
				/>
				<Text
					anchor={0.5}
					text={`${tier.value}x`}
					style={textStyle(fontSize, reached ? INK.ink : INK.snow, 0)}
				/>
			</Container>
		{/each}

		<!-- Present meter: 3 presents fill one level -->
		<Container y={treeHeight * 0.47}>
			{#each _.range(PRESENTS_PER_LEVEL) as i (i)}
				<Circle
					x={(i - 1) * fontSize * 1.6}
					anchor={0.5}
					diameter={fontSize * 1.2}
					backgroundColor={i < ladder.meter % PRESENTS_PER_LEVEL || ladder.maxed ? INK.berry : INK.ink}
					borderColor={INK.snow}
					borderWidth={3}
				/>
			{/each}
		</Container>
		<Text
			anchor={0.5}
			y={treeHeight * 0.4}
			text={ladder.minimum ? `MIN ${ladder.minimum}x` : 'NO MINIMUM'}
			style={textStyle(fontSize * 0.9, INK.snow, 4)}
		/>
	</Container>
{/if}
