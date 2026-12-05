import _ from 'lodash';

import { recordBookEvent, checkIsMultipleRevealEvents, type BookEventHandlerMap } from 'utils-book';
import { stateBet } from 'state-shared';

import { eventEmitter } from './eventEmitter';
import { playBookEvent } from './utils';
import { winLevelMap, type WinLevel, type WinLevelData } from './winLevelMap';
import {
	stateGame,
	stateGameDerived,
	resetLadders,
	LADDER_VALUES,
	getWinLevelDataByWinLevelAlias,
} from './stateGame.svelte';
import type { BookEvent, BookEventOfType, BookEventContext, DuelSide } from './typesBookEvent';
import type { Position, RawSymbol } from './types';

const winLevelSoundsPlay = ({ winLevelData }: { winLevelData: WinLevelData }) => {
	if (winLevelData?.alias === 'max') eventEmitter.broadcastAsync({ type: 'uiHide' });
	if (winLevelData?.sound?.sfx) {
		eventEmitter.broadcast({ type: 'soundOnce', name: winLevelData.sound.sfx });
	}
	if (winLevelData?.sound?.bgm) {
		eventEmitter.broadcast({ type: 'soundMusic', name: winLevelData.sound.bgm });
	}
	if (winLevelData?.type === 'big') {
		eventEmitter.broadcast({ type: 'soundLoop', name: 'sfx_bigwin_coinloop' });
	}
};

const winLevelSoundsStop = () => {
	eventEmitter.broadcast({ type: 'soundStop', name: 'sfx_bigwin_coinloop' });
	if (stateBet.activeBetModeKey === 'SUPERSPIN' || stateGame.gameType === 'freegame') {
		// check if SUPERSPIN, when finishing a bet.
		eventEmitter.broadcast({ type: 'soundMusic', name: 'bgm_freespin' });
	} else {
		eventEmitter.broadcast({ type: 'soundMusic', name: 'bgm_main' });
	}
	eventEmitter.broadcastAsync({ type: 'uiShow' });
};

const animateSymbols = async ({ positions }: { positions: Position[] }) => {
	eventEmitter.broadcast({ type: 'boardShow' });
	await eventEmitter.broadcastAsync({
		type: 'boardWithAnimateSymbols',
		symbolPositions: positions,
	});
};


const BONUS_TITLES = {
	silentNight: 'Silent Night',
	sleighRide: 'Sleigh Ride',
	krampusnacht: 'Krampusnacht',
	christmasMiracle: 'Christmas Miracle',
} as const;

const TRICK_CAPTIONS = {
	chimneyDrop: 'Chimney Drop!',
	giftWrap: 'Gift Wrap!',
	snowplow: 'Snowplow!',
} as const;

const ladderSide = (side?: DuelSide) => side ?? 'player';

// In a duel, every round event carries `side`. Switch the board's owner when the side changes.
const switchDuelSide = async (side?: DuelSide) => {
	if (!stateGame.duel.active || !side || side === stateGame.duel.side) return;
	stateGame.duel.side = side;
	await eventEmitter.broadcastAsync({ type: 'duelTurn', side });
};

const setBoardSymbols = (positions: Position[], rawSymbols: RawSymbol[]) => {
	positions.forEach((position, i) => {
		const reelSymbol = stateGame.board[position.reel].reelState.symbols[position.row];
		reelSymbol.rawSymbol = rawSymbols[i];
	});
};

const showMaxWin = async (amount: number) => {
	const winLevelData = getWinLevelDataByWinLevelAlias('max')!;
	eventEmitter.broadcast({ type: 'winShow' });
	winLevelSoundsPlay({ winLevelData });
	await eventEmitter.broadcastAsync({ type: 'winUpdate', amount, winLevelData });
	winLevelSoundsStop();
	eventEmitter.broadcast({ type: 'winHide' });
};

const playTumble = async (bookEvent: Pick<BookEventOfType<'tumbleBoard'>, 'newSymbols' | 'explodingSymbols'>) => {
	eventEmitter.broadcast({ type: 'boardHide' });
	eventEmitter.broadcast({ type: 'tumbleBoardShow' });
	eventEmitter.broadcast({ type: 'tumbleBoardInit', addingBoard: bookEvent.newSymbols });
	eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_multiplier_explosion_b' });
	await eventEmitter.broadcastAsync({
		type: 'tumbleBoardExplode',
		explodingPositions: bookEvent.explodingSymbols,
	});
	eventEmitter.broadcast({ type: 'tumbleBoardRemoveExploded' });
	await eventEmitter.broadcastAsync({ type: 'tumbleBoardSlideDown' });
	eventEmitter.broadcast({
		type: 'boardSettle',
		board: stateGameDerived
			.tumbleBoardCombined()
			.map((tumbleReel) => tumbleReel.map((tumbleSymbol) => tumbleSymbol.rawSymbol)),
	});
	eventEmitter.broadcast({ type: 'tumbleBoardReset' });
	eventEmitter.broadcast({ type: 'tumbleBoardHide' });
	eventEmitter.broadcast({ type: 'boardShow' });
};

const baseHandlers: BookEventHandlerMap<BookEvent, BookEventContext> = {
	reveal: async (bookEvent: BookEventOfType<'reveal'>, { bookEvents }: BookEventContext) => {
		eventEmitter.broadcast({ type: 'tumbleWinAmountReset' });
		const isBonusGame = checkIsMultipleRevealEvents({ bookEvents });
		if (isBonusGame) {
			eventEmitter.broadcast({ type: 'stopButtonEnable' });
			recordBookEvent({ bookEvent });
		}

		stateGame.gameType = bookEvent.gameType;
		await stateGameDerived.enhancedBoard.spin({ revealEvent: bookEvent });
		eventEmitter.broadcast({ type: 'soundScatterCounterClear' });
	},
	winInfo: async (bookEvent: BookEventOfType<'winInfo'>) => {
		const promise1 = async () => {
			eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_winlevel_small' });
			await animateSymbols({ positions: _.flatten(bookEvent.wins.map((win) => win.positions)) });
		};

		const promise2 = async () => {
			await eventEmitter.broadcastAsync({
				type: 'showClusterWinAmounts',
				wins: bookEvent.wins.map((win) => {
					return {
						win: win.meta.winWithoutMult,
						mult: win.meta.globalMult,
						result: win.meta.winWithoutMult * win.meta.globalMult,
						reel: win.meta.overlay.reel,
						row: win.meta.overlay.row,
					};
				}),
			});
		};

		await Promise.all([promise1(), promise2()]);
	},
	updateTumbleWin: async (bookEvent: BookEventOfType<'updateTumbleWin'>) => {
		if (bookEvent.amount > 0) {
			eventEmitter.broadcast({ type: 'tumbleWinAmountShow' });
			eventEmitter.broadcast({
				type: 'tumbleWinAmountUpdate',
				amount: bookEvent.amount,
				animate: false,
			});
		}
	},
	setTotalWin: async (bookEvent: BookEventOfType<'setTotalWin'>) => {
		if (stateGame.duel.active && bookEvent.side) {
			stateGame.duel.totals[bookEvent.side] = bookEvent.amount;
			return;
		}
		stateBet.winBookEventAmount = bookEvent.amount;
	},
	freeSpinTrigger: async (bookEvent: BookEventOfType<'freeSpinTrigger'>) => {
		// animate scatters
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_scatter_win_v2' });
		await animateSymbols({ positions: bookEvent.positions });
		// show free spin intro
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_superfreespin' });
		await eventEmitter.broadcastAsync({ type: 'uiHide' });
		await eventEmitter.broadcastAsync({ type: 'transition' });
		eventEmitter.broadcast({ type: 'freeSpinIntroShow' });
		eventEmitter.broadcast({ type: 'soundOnce', name: 'jng_intro_fs' });
		eventEmitter.broadcast({ type: 'soundMusic', name: 'bgm_freespin' });
		await eventEmitter.broadcastAsync({
			type: 'freeSpinIntroUpdate',
			totalFreeSpins: bookEvent.totalFs,
		});
		stateGame.gameType = 'freegame';
		eventEmitter.broadcast({ type: 'freeSpinIntroHide' });
		eventEmitter.broadcast({ type: 'boardFrameGlowShow' });
		eventEmitter.broadcast({ type: 'freeSpinCounterShow' });
		eventEmitter.broadcast({
			type: 'freeSpinCounterUpdate',
			current: undefined,
			total: bookEvent.totalFs,
		});
		await eventEmitter.broadcastAsync({ type: 'uiShow' });
		await eventEmitter.broadcastAsync({ type: 'drawerButtonShow' });
		eventEmitter.broadcast({ type: 'drawerFold' });
	},
	updateFreeSpin: async (bookEvent: BookEventOfType<'updateFreeSpin'>) => {
		eventEmitter.broadcast({ type: 'freeSpinCounterShow' });
		eventEmitter.broadcast({
			type: 'freeSpinCounterUpdate',
			current: bookEvent.amount,
			total: bookEvent.total,
		});
	},
	freeSpinEnd: async (bookEvent: BookEventOfType<'freeSpinEnd'>) => {
		if (stateGame.duel.active) {
			if (bookEvent.side) stateGame.duel.totals[bookEvent.side] = bookEvent.amount;
			return;
		}
		eventEmitter.broadcast({ type: 'ladderHide' });
		resetLadders();
		const winLevelData = winLevelMap[bookEvent.winLevel as WinLevel];

		await eventEmitter.broadcastAsync({ type: 'uiHide' });
		stateGame.gameType = 'basegame';
		eventEmitter.broadcast({ type: 'boardFrameGlowHide' });
		eventEmitter.broadcast({ type: 'freeSpinOutroShow' });
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_youwon_panel' });
		winLevelSoundsPlay({ winLevelData });
		await eventEmitter.broadcastAsync({
			type: 'freeSpinOutroCountUp',
			amount: bookEvent.amount,
			winLevelData,
		});
		winLevelSoundsStop();
		eventEmitter.broadcast({ type: 'freeSpinOutroHide' });
		eventEmitter.broadcast({ type: 'freeSpinCounterHide' });
		eventEmitter.broadcast({ type: 'tumbleWinAmountHide' });
		await eventEmitter.broadcastAsync({ type: 'transition' });
		await eventEmitter.broadcastAsync({ type: 'uiShow' });
		await eventEmitter.broadcastAsync({ type: 'drawerUnfold' });
		eventEmitter.broadcast({ type: 'drawerButtonHide' });
	},
	boardMultiplierInfo: async (bookEvent: BookEventOfType<'boardMultiplierInfo'>) => {
		eventEmitter.broadcast({ type: 'tumbleWinAmountShow' });
		await eventEmitter.broadcastAsync({
			type: 'tumbleWinAmountUpdate',
			amount: bookEvent.winInfo.tumbleWin,
			animate: false,
		});
		eventEmitter.broadcast({ type: 'multiplierBoardShow' });
		eventEmitter.broadcast({ type: 'multiplierBoardInit' });
		eventEmitter.broadcast({ type: 'soundOnce', name: 'tumble_win_4' });
		await eventEmitter.broadcastAsync({ type: 'multiplierBoardAnimate' });
		eventEmitter.broadcast({ type: 'boardWithMovingMultiplierTexts' });
		await eventEmitter.broadcastAsync({ type: 'multiplierBoardMove' });
		eventEmitter.broadcast({ type: 'multiplierBoardReset' });
		eventEmitter.broadcast({ type: 'multiplierBoardHide' });
		eventEmitter.broadcast({ type: 'multiplierTotalShow' });
		eventEmitter.broadcast({
			type: 'multiplierTotalUpdate',
			totalMultiplier: bookEvent.winInfo.boardMult,
		});
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_multiplier_win' });
		await eventEmitter.broadcastAsync({ type: 'multiplierTotalAnimate' });
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_multiplier_explosion_a' });
		eventEmitter.broadcast({ type: 'multiplierTotalHide' });
		await eventEmitter.broadcastAsync({
			type: 'tumbleWinAmountUpdate',
			amount: bookEvent.winInfo.totalWin,
			animate: true,
		});
	},
	tumbleBoard: async (bookEvent: BookEventOfType<'tumbleBoard'>) => {
		await playTumble(bookEvent);
	},
	setWin: async (bookEvent: BookEventOfType<'setWin'>) => {
		const winLevelData = winLevelMap[bookEvent.winLevel as WinLevel];

		eventEmitter.broadcast({ type: 'winShow' });
		winLevelSoundsPlay({ winLevelData });
		await eventEmitter.broadcastAsync({
			type: 'winUpdate',
			amount: bookEvent.amount,
			winLevelData,
		});
		winLevelSoundsStop();
		eventEmitter.broadcast({ type: 'winHide' });
	},
	finalWin: async (bookEvent: BookEventOfType<'finalWin'>) => {
		eventEmitter.broadcast({ type: 'tumbleWinAmountHide' });
	},

	// ---------------------------------------------------------------------------------------
	// Naughty or Nice
	// ---------------------------------------------------------------------------------------
	krampusTrick: async (bookEvent: BookEventOfType<'krampusTrick'>) => {
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_wild_explode' });
		await eventEmitter.broadcastAsync({
			type: 'krampusAppear',
			trick: bookEvent.trick,
			caption: TRICK_CAPTIONS[bookEvent.trick],
		});

		if (bookEvent.trick === 'giftWrap') {
			// Every copy of one bauble is wrapped into the same high symbol.
			setBoardSymbols(
				bookEvent.positions,
				bookEvent.positions.map(() => ({ name: bookEvent.to })),
			);
			await animateSymbols({ positions: bookEvent.positions });
		} else if (bookEvent.trick === 'chimneyDrop') {
			// Wreaths (and maybe the Golden Sack) come down the chimney onto non-winning symbols.
			setBoardSymbols(bookEvent.positions, bookEvent.symbols);
			eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_multiplier_landing' });
			await animateSymbols({ positions: bookEvent.positions });
		} else {
			// Snowplow: the cleared bauble is replaced from above, exactly like a tumble.
			bookEvent.paddingReplaced.forEach(({ reel, symbol }) => {
				stateGame.board[reel].reelState.symbols[0].rawSymbol = symbol;
			});
			await playTumble({
				explodingSymbols: bookEvent.positions,
				newSymbols: bookEvent.newSymbols,
			});
		}
		eventEmitter.broadcast({ type: 'krampusLeave' });
	},
	goldenSack: async (bookEvent: BookEventOfType<'goldenSack'>) => {
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_superfreespin' });
		await animateSymbols({ positions: [bookEvent.position] });
		await eventEmitter.broadcastAsync({
			type: 'bannerShow',
			title: "Santa's Golden Sack!",
			subtitle: 'Maximum win',
			tone: 'gold',
		});
	},
	wincap: async (bookEvent: BookEventOfType<'wincap'>) => {
		if (stateGame.duel.active) return; // the duel result presents the payout
		await showMaxWin(bookEvent.amount);
	},
	bonusStart: async (bookEvent: BookEventOfType<'bonusStart'>) => {
		const side = ladderSide(bookEvent.side);
		stateGame.ladder[side] = {
			show: true,
			meter: 0,
			level: bookEvent.level,
			minimum: bookEvent.minimum,
			maxed: bookEvent.level >= LADDER_VALUES.length - 1,
		};
		eventEmitter.broadcast({ type: 'ladderShow' });
		if (stateGame.duel.active) return;
		await eventEmitter.broadcastAsync({
			type: 'bannerShow',
			title: BONUS_TITLES[bookEvent.name],
			subtitle: bookEvent.minimum
				? `Tree Ladder starts at ${bookEvent.minimum}x`
				: 'Collect Presents to climb the Tree Ladder',
			tone: 'pine',
		});
	},
	ladderUpdate: async (bookEvent: BookEventOfType<'ladderUpdate'>) => {
		const side = ladderSide(bookEvent.side);
		const before = stateGame.ladder[side].level;
		stateGame.ladder[side] = {
			show: true,
			meter: bookEvent.meter,
			level: bookEvent.level,
			minimum: bookEvent.minimum,
			maxed: bookEvent.maxed,
		};
		eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_scatter_stop_3' });
		if (bookEvent.level > before) {
			await eventEmitter.broadcastAsync({
				type: 'bannerShow',
				title: bookEvent.maxed ? 'The star is lit!' : `Minimum ${bookEvent.minimum}x`,
				subtitle: `+${bookEvent.extraSpins} free spins`,
				tone: 'gold',
			});
		}
	},
	duelStart: async (bookEvent: BookEventOfType<'duelStart'>) => {
		await eventEmitter.broadcastAsync({ type: 'uiHide' });
		await eventEmitter.broadcastAsync({ type: 'transition' });
		stateGame.duel = {
			active: true,
			name: BONUS_TITLES[bookEvent.name],
			team: 'nice',
			side: 'player',
			totals: { player: 0, opponent: 0 },
		};
		resetLadders();
		stateGame.gameType = 'freegame';
		eventEmitter.broadcast({ type: 'soundMusic', name: 'bgm_freespin' });
		eventEmitter.broadcast({ type: 'boardFrameGlowShow' });
		// The side choice is presentation only: the result is already decided by the book.
		await eventEmitter.broadcastAsync({ type: 'duelPick' });
		eventEmitter.broadcast({ type: 'duelHudShow' });
		eventEmitter.broadcast({ type: 'freeSpinCounterShow' });
		await eventEmitter.broadcastAsync({ type: 'uiShow' });
	},
	duelResult: async (bookEvent: BookEventOfType<'duelResult'>) => {
		stateGame.duel.totals = { player: bookEvent.playerWin, opponent: bookEvent.opponentWin };
		await eventEmitter.broadcastAsync({
			type: 'duelResultShow',
			playerWins: bookEvent.playerWins,
			amount: bookEvent.amount,
		});
		stateBet.winBookEventAmount = bookEvent.amount;
		eventEmitter.broadcast({ type: 'duelHudHide' });
		eventEmitter.broadcast({ type: 'ladderHide' });
		eventEmitter.broadcast({ type: 'freeSpinCounterHide' });
		eventEmitter.broadcast({ type: 'boardFrameGlowHide' });
		await eventEmitter.broadcastAsync({ type: 'transition' });
		stateGame.duel.active = false;
		resetLadders();
		stateGame.gameType = 'basegame';
		winLevelSoundsStop();
	},
	// customised
	createBonusSnapshot: async (bookEvent: BookEventOfType<'createBonusSnapshot'>) => {
		const { bookEvents } = bookEvent;

		function findLastBookEvent<T>(type: T) {
			return _.findLast(bookEvents, (bookEvent) => bookEvent.type === type) as
				| BookEventOfType<T>
				| undefined;
		}

		const lastFreeSpinTriggerEvent = findLastBookEvent('freeSpinTrigger' as const);
		const lastUpdateFreeSpinEvent = findLastBookEvent('updateFreeSpin' as const);
		const lastSetTotalWinEvent = findLastBookEvent('setTotalWin' as const);

		if (lastFreeSpinTriggerEvent) await playBookEvent(lastFreeSpinTriggerEvent, { bookEvents });
		if (lastUpdateFreeSpinEvent) playBookEvent(lastUpdateFreeSpinEvent, { bookEvents });
		if (lastSetTotalWinEvent) playBookEvent(lastSetTotalWinEvent, { bookEvents });
	},
};

// Wrap every handler so duel books switch the board to the right side before an event plays.
export const bookEventHandlerMap = Object.fromEntries(
	Object.entries(baseHandlers).map(([type, handler]) => [
		type,
		async (bookEvent: BookEvent, context: BookEventContext) => {
			await switchDuelSide((bookEvent as { side?: DuelSide }).side);
			await (handler as (e: BookEvent, c: BookEventContext) => Promise<void>)(bookEvent, context);
		},
	]),
) as typeof baseHandlers;
