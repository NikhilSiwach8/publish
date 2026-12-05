<script lang="ts" module>
	export type EmitterEventFreeSpinCounter =
		| { type: 'freeSpinCounterShow' }
		| { type: 'freeSpinCounterHide' }
		| { type: 'freeSpinCounterUpdate'; current?: number; total?: number };
</script>

<script lang="ts">
	import { MainContainer } from 'components-layout';
	import { FadeContainer } from 'components-pixi';
	import { Rectangle, Text } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { SYMBOL_SIZE } from '../game/constants';
	import { INK, textStyle } from '../game/style';

	const context = getContext();

	let show = $state(false);
	let current = $state(0);
	let total = $state(0);

	context.eventEmitter.subscribeOnMount({
		freeSpinCounterShow: () => (show = true),
		freeSpinCounterHide: () => (show = false),
		freeSpinCounterUpdate: (emitterEvent) => {
			if (emitterEvent.current !== undefined) current = emitterEvent.current;
			if (emitterEvent.total !== undefined) total = emitterEvent.total;
		},
	});

	// Right of the grid on wide screens; above the grid's left corner on portrait screens.
	const board = $derived(context.stateGameDerived.boardLayout());
	const stacked = $derived(context.stateLayoutDerived.isStacked());
	const pos = $derived(
		stacked
			? { x: board.x - board.width * 0.3, y: board.y - board.height / 2 - H * 0.95 }
			: { x: board.x + board.width / 2 + W * 0.75, y: board.y - board.height / 2 + H * 0.6 },
	);
	const W = SYMBOL_SIZE * 1.7;
	const H = SYMBOL_SIZE * 0.5;
</script>

<MainContainer>
	<FadeContainer {show} x={pos.x} y={pos.y}>
		<Rectangle anchor={0.5} width={W} height={H} borderRadius={H / 2} backgroundColor={INK.ink} borderColor={INK.gold} borderWidth={4} />
		<Text anchor={0.5} text={`SPIN ${current} / ${total}`} style={textStyle(H * 0.48, INK.snow, 0)} />
	</FadeContainer>
</MainContainer>
