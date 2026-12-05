<script lang="ts" module>
	export type EmitterEventMultiplierTotal =
		| { type: 'multiplierTotalShow' }
		| { type: 'multiplierTotalHide' }
		| { type: 'multiplierTotalUpdate'; totalMultiplier: number }
		| { type: 'multiplierTotalAnimate' };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn } from 'svelte/easing';
	import { Container, Sprite, Text } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import { getContext } from '../game/context';
	import { SYMBOL_SIZE } from '../game/constants';
	import { INK, textStyle } from '../game/style';
	import BoardContainer from './BoardContainer.svelte';

	const context = getContext();

	let show = $state(false);
	let totalMultiplier = $state(0);
	const scale = new Tween(0);
	const ms = (v: number) => v / Math.max(stateBetDerived.timeScale(), 0.25);

	// The summed Wreath value: a big wreath stamps onto the centre of the grid, then bursts.
	context.eventEmitter.subscribeOnMount({
		multiplierTotalShow: () => (show = true),
		multiplierTotalHide: () => (show = false),
		multiplierTotalUpdate: (emitterEvent) => (totalMultiplier = emitterEvent.totalMultiplier),
		multiplierTotalAnimate: async () => {
			scale.set(0, { duration: 0 });
			await scale.set(1, { duration: ms(320), easing: backOut });
			await new Promise((r) => setTimeout(r, ms(450)));
			await scale.set(1.25, { duration: ms(160), easing: cubicIn });
		},
	});
</script>

{#if show}
	<BoardContainer>
		<Container
			x={context.stateGameDerived.boardLayout().width * 0.5}
			y={context.stateGameDerived.boardLayout().height * 0.5}
			scale={scale.current}
		>
			<Sprite key="M" anchor={0.5} width={SYMBOL_SIZE * 2.6} height={SYMBOL_SIZE * 2.6} />
			<Text anchor={0.5} text={`${totalMultiplier}x`} style={textStyle(SYMBOL_SIZE * 0.8, INK.snow, 10)} />
		</Container>
	</BoardContainer>
{/if}
