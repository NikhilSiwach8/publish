<script lang="ts" module>
	import type { WinLevelData } from '../game/winLevelMap';

	export type EmitterEventFreeSpinOutro =
		| { type: 'freeSpinOutroShow' }
		| { type: 'freeSpinOutroHide' }
		| { type: 'freeSpinOutroCountUp'; amount: number; winLevelData: WinLevelData };
</script>

<script lang="ts">
	import { Container, Rectangle, Text } from 'pixi-svelte';
	import { FadeContainer, WinCountUpProvider, ResponsiveText } from 'components-pixi';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';
	import { waitForResolve } from 'utils-shared/wait';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { OnMount } from 'components-shared';

	import { getContext } from '../game/context';
	import { INK, textStyle } from '../game/style';
	import PressToContinue from './PressToContinue.svelte';
	import WinCoins from './WinCoins.svelte';

	const context = getContext();

	let show = $state(true);
	const main = $derived(context.stateLayoutDerived.mainLayout());
	let amount = $state(0);
	let winLevelData = $state<WinLevelData>();
	let oncomplete = $state(() => {});
	let onCountUpComplete = $state(() => {});

	context.eventEmitter.subscribeOnMount({
		freeSpinOutroShow: () => (show = true),
		freeSpinOutroHide: async () => (show = false),
		freeSpinOutroCountUp: async (emitterEvent) => {
			amount = emitterEvent.amount;
			winLevelData = emitterEvent.winLevelData;
			await waitForResolve((resolve) => (oncomplete = resolve));
		},
	});
</script>

<FadeContainer {show}>
	{#if winLevelData}
		{@const duration = winLevelData.presentDuration}
		{@const isBigWin = winLevelData.type === 'big'}
		<WinCountUpProvider {amount} {duration} oncomplete={() => onCountUpComplete()}>
			{#snippet children({ countUpAmount, startCountUp, finishCountUp, countUpCompleted })}
				<OnMount onmount={() => startCountUp()} />

				<CanvasSizeRectangle backgroundColor={INK.ink} backgroundAlpha={0.6} />

				<MainContainer>
					<Container x={main.width / 2} y={main.height * 0.46}>
						<Rectangle anchor={0.5} width={680} height={400} borderRadius={18} backgroundColor={INK.berry} borderColor={INK.snow} borderWidth={8} />
						<Rectangle anchor={0.5} width={646} height={366} borderRadius={12} backgroundAlpha={0} borderColor={INK.ink} borderWidth={3} />
						<Text anchor={0.5} y={-110} text={isBigWin ? 'WHAT A NIGHT!' : 'MERRY CHRISTMAS'} style={textStyle(48, INK.gold, 6)} />
						<Text anchor={0.5} y={-40} text="TOTAL WIN" style={textStyle(34, INK.snow, 5)} />
						<ResponsiveText
							anchor={0.5}
							y={60}
							text={bookEventAmountToCurrencyString(countUpAmount)}
							style={textStyle(110, INK.snow, 9)}
							maxWidth={600}
						/>
					</Container>
				</MainContainer>

				<WinCoins emit={!countUpCompleted} levelAlias={winLevelData?.alias} />

				<PressToContinue onpress={() => (countUpCompleted ? oncomplete() : finishCountUp())} />
			{/snippet}
		</WinCountUpProvider>
	{/if}
</FadeContainer>
