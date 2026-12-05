import _ from 'lodash';

import type { RawSymbol, SymbolState } from './types';

export const SYMBOL_SIZE = 100;

export const REEL_PADDING = 0.53;

// initial board (padded top and bottom)
export const INITIAL_BOARD: RawSymbol[][] = [
	[{ name: 'L1' }, { name: 'H2' }, { name: 'L3' }, { name: 'H4' }, { name: 'L5' }, { name: 'L2' }, { name: 'H1' }],
	[{ name: 'H3' }, { name: 'L4' }, { name: 'S', scatter: true }, { name: 'L1' }, { name: 'H2' }, { name: 'L5' }, { name: 'L3' }],
	[{ name: 'L2' }, { name: 'H1' }, { name: 'L5' }, { name: 'M', multiplier: 10 }, { name: 'L3' }, { name: 'H4' }, { name: 'L4' }],
	[{ name: 'H4' }, { name: 'L3' }, { name: 'L2' }, { name: 'H3' }, { name: 'L1' }, { name: 'S', scatter: true }, { name: 'L5' }],
	[{ name: 'L5' }, { name: 'M', multiplier: 10 }, { name: 'H1' }, { name: 'L4' }, { name: 'H2' }, { name: 'L1' }, { name: 'L2' }],
	[{ name: 'H2' }, { name: 'L1' }, { name: 'H3' }, { name: 'L5' }, { name: 'L4' }, { name: 'H1' }, { name: 'L3' }],
];

export const BOARD_DIMENSIONS = { x: INITIAL_BOARD.length, y: INITIAL_BOARD[0].length - 2 };

export const BOARD_SIZES = {
	width: SYMBOL_SIZE * BOARD_DIMENSIONS.x,
	height: SYMBOL_SIZE * BOARD_DIMENSIONS.y,
};

export const BACKGROUND_RATIO = 2039 / 1000;
export const PORTRAIT_BACKGROUND_RATIO = 1242 / 2208;
const PORTRAIT_RATIO = 800 / 1422;
const LANDSCAPE_RATIO = 1600 / 900;
const DESKTOP_RATIO = 1422 / 800;

const DESKTOP_HEIGHT = 800;
const LANDSCAPE_HEIGHT = 900;
const PORTRAIT_HEIGHT = 1422;
export const DESKTOP_MAIN_SIZES = { width: DESKTOP_HEIGHT * DESKTOP_RATIO, height: DESKTOP_HEIGHT };
export const LANDSCAPE_MAIN_SIZES = {
	width: LANDSCAPE_HEIGHT * LANDSCAPE_RATIO,
	height: LANDSCAPE_HEIGHT,
};
export const PORTRAIT_MAIN_SIZES = {
	width: PORTRAIT_HEIGHT * PORTRAIT_RATIO,
	height: PORTRAIT_HEIGHT,
};

export const HIGH_SYMBOLS = ['H1', 'H2', 'H3', 'H4'];

export const INITIAL_SYMBOL_STATE: SymbolState = 'static';

const HIGH_SYMBOL_SIZE = 0.9;
const LOW_SYMBOL_SIZE = 0.9;
const SPECIAL_SYMBOL_SIZE = 1;

const SPIN_OPTIONS_SHARED = {
	reelFallInDelay: 80,
	reelPaddingMultiplierNormal: 1.25,
	reelPaddingMultiplierAnticipated: 18,
	reelFallOutDelay: 145,
};

export const SPIN_OPTIONS_DEFAULT = {
	...SPIN_OPTIONS_SHARED,
	symbolFallInSpeed: 3.5,
	symbolFallInInterval: 30,
	symbolFallInBounceSpeed: 0.15,
	symbolFallInBounceSizeMulti: 0.5,
	symbolFallOutSpeed: 3.5,
	symbolFallOutInterval: 20,
};

export const SPIN_OPTIONS_FAST = {
	...SPIN_OPTIONS_SHARED,
	symbolFallInSpeed: 7,
	symbolFallInInterval: 0,
	symbolFallInBounceSpeed: 0.3,
	symbolFallInBounceSizeMulti: 0.25,
	symbolFallOutSpeed: 7,
	symbolFallOutInterval: 0,
};

export const MOTION_BLUR_VELOCITY = 31;

export const zIndexes = {
	background: {
		backdrop: -3,
		normal: -2,
		feature: -1,
	},
};

// Every symbol is a static sprite (frontend/art); win / land / explosion are animated in code (Symbol.svelte).
const sprite = (assetKey: string, size = 0.92) => ({
	type: 'sprite' as const,
	assetKey,
	sizeRatios: { width: size, height: size },
});

const allStates = (info: ReturnType<typeof sprite>) => ({
	static: info,
	spin: info,
	land: info,
	win: info,
	postWinStatic: info,
	explosion: info,
});

export const SYMBOL_INFO_MAP = {
	H1: allStates(sprite('H1', HIGH_SYMBOL_SIZE)),
	H2: allStates(sprite('H2', HIGH_SYMBOL_SIZE)),
	H3: allStates(sprite('H3', HIGH_SYMBOL_SIZE)),
	H4: allStates(sprite('H4', HIGH_SYMBOL_SIZE)),
	L1: allStates(sprite('L1', LOW_SYMBOL_SIZE)),
	L2: allStates(sprite('L2', LOW_SYMBOL_SIZE)),
	L3: allStates(sprite('L3', LOW_SYMBOL_SIZE)),
	L4: allStates(sprite('L4', LOW_SYMBOL_SIZE)),
	L5: allStates(sprite('L5', LOW_SYMBOL_SIZE)),
	S: allStates(sprite('S', SPECIAL_SYMBOL_SIZE)),
	M: allStates(sprite('M', SPECIAL_SYMBOL_SIZE)),
	X: allStates(sprite('X', SPECIAL_SYMBOL_SIZE)),
} as const;

export const SCATTER_LAND_SOUND_MAP = {
	1: 'sfx_scatter_stop_1',
	2: 'sfx_scatter_stop_2',
	3: 'sfx_scatter_stop_3',
	4: 'sfx_scatter_stop_4',
	5: 'sfx_scatter_stop_5',
} as const;
