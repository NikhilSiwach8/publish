<script lang="ts" module>
	import type { WinLevelData } from '../game/winLevelMap';

	export type EmitterEventWin =
		| { type: 'winShow' }
		| { type: 'winHide' }
		| { type: 'winUpdate'; amount: number; winLevelData: WinLevelData };
</script>

<script lang="ts">
	import { Container, Rectangle, Text } from 'pixi-svelte';
	import { FadeContainer, WinCountUpProvider, ResponsiveText } from 'components-pixi';
	import { waitForResolve, waitForTimeout } from 'utils-shared/wait';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { OnMount } from 'components-shared';

	import WinCoins from './WinCoins.svelte';
	import { INK, textStyle } from '../game/style';
	import PressToContinue from './PressToContinue.svelte';
	import { SYMBOL_SIZE } from '../game/constants';
	import { getContext } from '../game/context';

	const context = getContext();

	let show = $state(false);
	let amount = $state(0);
	let winLevelData = $state<WinLevelData>();
	let oncomplete = $state(() => {});
	let onCountUpComplete = $state(() => {});

	context.eventEmitter.subscribeOnMount({
		winShow: () => (show = true),
		winHide: () => (show = false),
		winUpdate: async (emitterEvent) => {
			amount = emitterEvent.amount;
			winLevelData = emitterEvent.winLevelData;
			await waitForResolve((resolve) => (oncomplete = resolve));
		},
	});
</script>

<FadeContainer {show}>
	{#if winLevelData}
		{@const isBigWin = winLevelData.type === 'big'}
		{@const duration = winLevelData.presentDuration}
		<WinCountUpProvider {amount} {duration} oncomplete={() => onCountUpComplete()}>
			{#snippet children({ countUpAmount, startCountUp, finishCountUp, countUpCompleted })}
				{#if isBigWin}
					<CanvasSizeRectangle backgroundColor={INK.ink} backgroundAlpha={0.55} />
				{/if}

				<OnMount
					onmount={async () => {
						await startCountUp();
						await waitForTimeout(300);
						oncomplete();
					}}
				/>

				<MainContainer>
					<Container
						x={context.stateGameDerived.boardLayout().x}
						y={context.stateGameDerived.boardLayout().y}
					>
						{#if winLevelData?.text}
							<!-- Big win: a stamped title over the count-up -->
							<Rectangle anchor={0.5} y={-SYMBOL_SIZE * 1.15} width={SYMBOL_SIZE * 5.2} height={SYMBOL_SIZE * 1.15} borderRadius={14} backgroundColor={INK.berry} borderColor={INK.snow} borderWidth={8} />
							<Text anchor={0.5} y={-SYMBOL_SIZE * 1.15} text={winLevelData.text} style={textStyle(SYMBOL_SIZE * 0.75, INK.snow, 8)} />
							<ResponsiveText
								anchor={0.5}
								y={SYMBOL_SIZE * 0.35}
								maxWidth={SYMBOL_SIZE * 7}
								text={bookEventAmountToCurrencyString(countUpAmount)}
								style={textStyle(SYMBOL_SIZE * 1.3, INK.gold, 12)}
							/>
						{:else}
							<ResponsiveText
								anchor={0.5}
								maxWidth={SYMBOL_SIZE * 6}
								text={bookEventAmountToCurrencyString(countUpAmount)}
								style={textStyle(SYMBOL_SIZE * 0.8, INK.gold, 9)}
							/>
						{/if}
					</Container>
				</MainContainer>

				<WinCoins emit={!countUpCompleted} levelAlias={winLevelData?.alias} />

				<PressToContinue onpress={() => (countUpCompleted ? oncomplete() : finishCountUp())} />
			{/snippet}
		</WinCountUpProvider>
	{/if}
</FadeContainer>
