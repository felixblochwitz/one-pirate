<script lang="ts">
	import config from '../game/config';

	const symbols = {
		H1: 'Captain',
		H2: 'Swordsman',
		H3: 'Cook',
		H4: 'Navigator',
		H5: 'Sharpshooter',
		L1: 'A',
		L2: 'K',
		L3: 'Q',
		L4: 'J',
		L5: '10',
		L6: '9',
	};
</script>

<section>
	<h2>One Pirate · 243 ways to win</h2>
	<p>
		Match a symbol in any row on at least three consecutive reels starting on the left. Only the
		longest match for each symbol pays. Multiply the number of matches on each winning reel to count
		ways. For example, 2 × 1 × 3 gives six ways.
	</p>
	<p>Each way pays the following multiple of the base bet:</p>
	<table>
		<thead><tr><th>Symbol</th><th>3 reels</th><th>4 reels</th><th>5 reels</th></tr></thead>
		<tbody>
			{#each Object.entries(symbols) as [id, name]}
				<tr>
					<th>{name}</th>
					{#each [...config.symbols[id as keyof typeof symbols].paytable].reverse() as entry}
						<td>{Object.values(entry)[0]}×</td>
					{/each}
				</tr>
			{/each}
		</tbody>
	</table>
	<p>
		Wilds on reels 2–5 substitute for any regular symbol. During free spins, wild multipliers
		multiply together on each way that uses them.
	</p>
	<p>
		3, 4 or 5 straw hat scatters anywhere award 8, 12 or 15 free spins respectively. During free
		spins, 2, 3, 4 or 5 scatters add 3, 5, 8 or 12 spins respectively.
	</p>
	<p>Maximum win: 5,000× the base bet. Target RTP: 96.70%.</p>
</section>

<style>
	section {
		max-width: 36rem;
		text-align: left;
		line-height: 1.45;
	}
	table {
		width: 100%;
		text-align: right;
	}
	th:first-child {
		text-align: left;
	}
	tbody tr:nth-child(odd) {
		background: #ffffff12;
	}
</style>
