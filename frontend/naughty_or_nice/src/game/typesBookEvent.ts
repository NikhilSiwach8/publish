import type { BetType } from 'rgs-requests';

import type { SymbolName, RawSymbol, GameType, Position } from './types';

type BookEventReveal = {
	index: number;
	side?: DuelSide;
	type: 'reveal';
	board: RawSymbol[][];
	paddingPositions: number[];
	anticipation: number[];
	gameType: GameType;
};

type BookEventWinInfo = {
	index: number;
	side?: DuelSide;
	type: 'winInfo';
	totalWin: number;
	wins: {
		symbol: SymbolName;
		win: number;
		positions: Position[];
		meta: {
			globalMult: number;
			clusterMult: number;
			winWithoutMult: number;
			overlay: Position;
		};
	}[];
};

type BookEventSetTumbleWin = {
	index: number;
	side?: DuelSide;
	type: 'updateTumbleWin';
	amount: number;
};

type BookEventSetTotalWin = {
	index: number;
	side?: DuelSide;
	type: 'setTotalWin';
	amount: number;
};

type BookEventFreeSpinTrigger = {
	index: number;
	type: 'freeSpinTrigger';
	totalFs: number;
	positions: Position[];
};

type BookEventUpdateFreeSpin = {
	index: number;
	side?: DuelSide;
	type: 'updateFreeSpin';
	amount: number;
	total: number;
};

type BookEventFreeSpinEnd = {
	index: number;
	side?: DuelSide;
	type: 'freeSpinEnd';
	amount: number;
	winLevel: number;
};

type BookEventBoardMultiplierInfo = {
	index: number;
	side?: DuelSide;
	type: 'boardMultiplierInfo';
	multInfo: {
		positions: (Position & { multiplier: number })[];
	};
	winInfo: {
		tumbleWin: number;
		boardMult: number;
		totalWin: number;
	};
};

type BookEventTumbleBoard = {
	index: number;
	side?: DuelSide;
	type: 'tumbleBoard';
	explodingSymbols: Position[];
	newSymbols: RawSymbol[][];
};

type BookEventFinalWin = {
	index: number;
	type: 'finalWin';
	amount: number;
};

type BookEventSetWin = {
	index: number;
	side?: DuelSide;
	type: 'setWin';
	amount: number;
	winLevel: number;
};

// Naughty or Nice events (games/naughty_or_nice/game_events.py)
export type DuelSide = 'player' | 'opponent';

type BookEventKrampusTrick = {
	index: number;
	type: 'krampusTrick';
	side?: DuelSide;
	positions: Position[];
} & (
	| { trick: 'chimneyDrop'; symbols: RawSymbol[] }
	| { trick: 'giftWrap'; from: SymbolName; to: SymbolName }
	| {
			trick: 'snowplow';
			symbol: SymbolName;
			paddingReplaced: { reel: number; symbol: RawSymbol }[];
			newSymbols: RawSymbol[][];
	  }
);

type BookEventGoldenSack = {
	index: number;
	type: 'goldenSack';
	side?: DuelSide;
	position: Position;
	amount: number;
};

type BookEventWincap = {
	index: number;
	type: 'wincap';
	side?: DuelSide;
	amount: number;
};

type BookEventBonusStart = {
	index: number;
	type: 'bonusStart';
	side?: DuelSide;
	tier: 3 | 4 | 5 | 6;
	name: 'silentNight' | 'sleighRide' | 'krampusnacht' | 'christmasMiracle';
	level: number;
	minimum: number;
};

type BookEventLadderUpdate = {
	index: number;
	type: 'ladderUpdate';
	side?: DuelSide;
	collected: number;
	meter: number;
	level: number;
	minimum: number;
	extraSpins: number;
	maxed: boolean;
};

type BookEventDuelStart = {
	index: number;
	type: 'duelStart';
	tier: 3 | 4 | 5 | 6;
	name: BookEventBonusStart['name'];
};

type BookEventDuelResult = {
	index: number;
	type: 'duelResult';
	playerWin: number;
	opponentWin: number;
	playerWins: boolean;
	amount: number;
};

// customised
type BookEventCreateBonusSnapshot = {
	index: number;
	type: 'createBonusSnapshot';
	bookEvents: BookEvent[];
};

export type BookEvent =
	| BookEventReveal
	| BookEventWinInfo
	| BookEventBoardMultiplierInfo
	| BookEventSetTumbleWin
	| BookEventSetTotalWin
	| BookEventFreeSpinTrigger
	| BookEventUpdateFreeSpin
	| BookEventTumbleBoard
	| BookEventCreateBonusSnapshot
	| BookEventFinalWin
	| BookEventSetWin
	| BookEventFreeSpinEnd
	| BookEventKrampusTrick
	| BookEventGoldenSack
	| BookEventWincap
	| BookEventBonusStart
	| BookEventLadderUpdate
	| BookEventDuelStart
	| BookEventDuelResult
	// customised
	| BookEventCreateBonusSnapshot;

export type Bet = BetType<BookEvent>;
export type BookEventOfType<T> = Extract<BookEvent, { type: T }>;
export type BookEventContext = { bookEvents: BookEvent[] };
