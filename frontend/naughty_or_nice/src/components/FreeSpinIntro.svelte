<script lang="ts" module>
	export type EmitterEventFreeSpinIntro =
		| { type: 'freeSpinIntroShow' }
		| { type: 'freeSpinIntroHide' }
		| { type: 'freeSpinIntroUpdate'; totalFreeSpins: number };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { FadeContainer } from 'components-pixi';
	import { waitForResolve } from 'utils-shared/wait';
	import { Container, Rectangle, Sprite, Text } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { INK, textStyle } from '../game/style';
	import PressToContinue from './PressToContinue.svelte';

	const context = getContext();

	let show = $state(false);
	let freeSpins = $state(0);
	let oncomplete = $state(() => {});
	const pop = new Tween(0);

	context.eventEmitter.subscribeOnMount({
		freeSpinIntroShow: () => {
			show = true;
			pop.set(0, { duration: 0 });
			pop.set(1, { duration: 420, easing: backOut });
		},
		freeSpinIntroHide: () => (show = false),
		freeSpinIntroUpdate: async (emitterEvent) => {
			freeSpins = emitterEvent.totalFreeSpins;
			await waitForResolve((resolve) => (oncomplete = resolve));
		},
	});

	const main = $derived(context.stateLayoutDerived.mainLayout());
</script>

<FadeContainer {show}>
	<CanvasSizeRectangle backgroundColor={INK.ink} backgroundAlpha={0.6} />
	<MainContainer>
		<Container x={main.width / 2} y={main.height * 0.46} scale={pop.current}>
			<Sprite key="signPanel" anchor={0.5} width={860} height={476} />
			<Sprite key="S" anchor={0.5} x={-265} y={75} width={110} height={110} />
			<Sprite key="S" anchor={0.5} x={265} y={75} width={110} height={110} />
			<Text anchor={0.5} y={-45} text="THE PRESENTS ARE OPEN" style={textStyle(34, INK.gold, 5)} />
			<Text anchor={0.5} y={55} text={`${freeSpins}`} style={textStyle(140, INK.snow, 10)} />
			<Text anchor={0.5} y={160} text="FREE SPINS" style={textStyle(48, INK.snow, 7)} />
		</Container>
	</MainContainer>
	<PressToContinue onpress={() => oncomplete()} />
</FadeContainer>
