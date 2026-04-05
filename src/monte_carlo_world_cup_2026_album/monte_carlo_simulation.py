import random
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


class MonteCarloTrading:

    def __init__(self, total_stickers, stickers_in_pkg, n_iter=10000, seed=42):
        self.total_stickers = total_stickers
        self.stickers_in_pkg = stickers_in_pkg
        self.n_iter = n_iter
        self.seed = seed
        random.seed(self.seed)

    def execute_one_agent(self):

        iteration_results_df = pd.DataFrame(columns=['iteration', 'n_packets', 'n_stickers_to_exchange'],)
        for i in range(self.n_iter):
            print(f"Starting Iteration {i + 1}")
            packets, stickers_to_exchange = self.trading_one_agent()
            iter_df = pd.DataFrame({'iteration': [i], 'n_packets': [packets], 'n_stickers_to_exchange': [sum(stickers_to_exchange.values())]})
            iteration_results_df = pd.concat([iteration_results_df, iter_df], ignore_index=True)
            print(f"Ending iteration after opening {packets} packets")

        return iteration_results_df

    def boxplot_n_agents(self, iteration_results, path):

        "Boxplot + swarm plot the distribution per agent in one graph"

        plt.figure(figsize=(12, 6))
        sns.violinplot(x='agent', y='n_packets', data=iteration_results, hue='agent')
        plt.title('Boxplot Plot of Packets Opened by Each Agent')
        plt.xlabel('Agent')
        plt.ylabel('Number of Packets Opened')
        plt.grid(axis='y', alpha=0.75)
        plt.savefig(path)

    def plot_packets_distribution(self, iteration_results_df, path):
        """
        Plot the distribution of packets opened.

        Parameters
        ----------
        iteration_results_df : pd.DataFrame
            DataFrame containing the iteration results.
        path : str
            Path to save the plot.
        """

        plt.figure(figsize=(10, 6))
        plt.hist(iteration_results_df['n_packets'], bins=30, alpha=0.7, color='blue', edgecolor='black')
        plt.title('Distribution of Packets Opened')
        plt.xlabel('Number of Packets')
        plt.ylabel('Frequency')
        plt.grid(axis='y', alpha=0.75)
        plt.savefig(path)

    def get_statistics(self, iteration_results_df):

        """
        Compute statistics from the iteration results.

        Parameters
        ----------
        iteration_results_df : pd.DataFrame
            DataFrame containing the iteration results.

        Returns
        -------
        stats_df : pd.DataFrame
            DataFrame containing the computed statistics.
        """

        stats_df = pd.DataFrame({
            'mean': iteration_results_df.mean(),
            'std': iteration_results_df.std(),
            'min': iteration_results_df.min(),
            '25%': iteration_results_df.quantile(0.25),
            '50%': iteration_results_df.quantile(0.5),
            '75%': iteration_results_df.quantile(0.75),
            'max': iteration_results_df.max(),
            'IQR': iteration_results_df.quantile(0.75) - iteration_results_df.quantile(0.25),
            'range': iteration_results_df.max() - iteration_results_df.min(),
            '90-10%': iteration_results_df.quantile(0.90) - iteration_results_df.quantile(0.10)
        })
        return stats_df

    def execute_multiple_agents(self, n_agents):

        """
        Execute the simulation with multiple agents.

        Parameters
        ----------
        n_agents : int
            Number of agents participating in the simulation.

        Returns
        -------
        iteration_results_df : pd.DataFrame
            DataFrame containing the results of the iterations.
        """

        iteration_results_df = pd.DataFrame(columns=['iteration', 'n_packets', 'n_stickers_to_exchange'],)
        for i in range(self.n_iter):
            print(f"Starting Iteration {i + 1}")
            agents_results = self.trading_multiple_agents(n_agents)

            # saving info for first and second agents
            for agent_result in agents_results:
                iter_df_agent = pd.DataFrame({'iteration': [i], 'agent': [agent_result['agent_id']], 'n_packets': [agent_result['packets']], 'n_stickers_to_exchange': [sum(agent_result['stickers_to_exchange'].values())]})
                iteration_results_df = pd.concat([iteration_results_df, iter_df_agent], ignore_index=True)
            print(f"Ending iteration after opening {agents_results[0]['packets']} packets for agent top 1")
            print(f"Ending iteration after opening {agents_results[-1]['packets']} packets for agent top {n_agents}")

        return iteration_results_df

    def trading_one_agent(self):

        """
        Simulate packet opening process:
        1. Agent opens a packet and receives stickers.
        2. Agent checks if album is complete.
        3. If not complete, agent trades duplicate stickers.

        Returns
        -------
        packets : int
            Number of packets opened.
        stickers_to_exchange : dict
            Stickers available for exchange (duplicate stickers).
        """

        stickers_to_exchange = dict()
        packets = 0
        album = list()
        while True:

            # print("-- Starting iteration with album: {}".format(album))

            if len(album) < self.total_stickers:
                packet = random.sample(range(self.total_stickers), self.stickers_in_pkg)

                # Agent can have 2 types of stickers: new ones and repeated ones
                new_stickers = [sticker for sticker in packet if sticker not in album]
                repeated_stickers = [sticker for sticker in packet if sticker in album]

                # print("new_stickers: {}".format(new_stickers))

                # Count repeated stickers to simulate the stack one would get in real life
                for sticker in repeated_stickers:
                    if sticker not in stickers_to_exchange:
                        stickers_to_exchange[sticker] = 0
                    stickers_to_exchange[sticker] += 1

                # print("repeated_stickers: {}".format(repeated_stickers))
                
                # Adds to album
                album.extend(new_stickers)
                packets += 1
            
            else:
                break

        return packets, stickers_to_exchange

    def trading_multiple_agents(self, n_agents):
        """
        Simulate packet opening with multiple agents.

        Per round:
        1. Every incomplete agent opens exactly one packet.
        2. All incomplete agents trade duplicates with each other until
        no more useful trades are possible in that round.
        3. Then a new round starts, and incomplete agents open packets again.

        Parameters
        ----------
        n_agents : int
            Number of agents participating in the simulation.

        Returns
        -------
        results : list of dict
            Agents ordered by completion:
            - first completed at position 0
            - second at position 1
            - ...
        """

        all_stickers = set(range(self.total_stickers))

        agents = []
        completion_rank = 0

        for agent_id in range(n_agents):
            agents.append({
                "agent_id": agent_id,
                "album": set(),
                "stickers_to_exchange": {},
                "packets": 0,
                "completed": False,
                "completion_rank": None
            })

        while True:
            
            # print("--New opening round:")
            # for agent in agents:
            #     print("Agent {}".format(agent["agent_id"]))
            #     print("Album: {}".format(agent["album"]))
            #     print("Packets opened: {}".format(agent["packets"]))
            #     print("Stickers to exchange: {}".format(agent["stickers_to_exchange"]))


            incomplete_agents = [agent for agent in agents if not agent["completed"]]

            if not incomplete_agents:
                break

            # ---------------------------------
            # ROUND STEP 1: each incomplete agent opens one packet
            # ---------------------------------

            for agent in incomplete_agents:
                packet = random.sample(range(self.total_stickers), self.stickers_in_pkg)

                new_stickers = [sticker for sticker in packet if sticker not in agent["album"]]
                repeated_stickers = [sticker for sticker in packet if sticker in agent["album"]]

                for sticker in repeated_stickers:
                    if sticker not in agent["stickers_to_exchange"]:
                        agent["stickers_to_exchange"][sticker] = 0
                    agent["stickers_to_exchange"][sticker] += 1

                agent["album"].update(new_stickers)
                agent["packets"] += 1

            # mark agents who completed from opening packets
            for agent in incomplete_agents:
                if not agent["completed"] and len(agent["album"]) == self.total_stickers:
                    agent["completed"] = True
                    agent["completion_rank"] = completion_rank
                    completion_rank += 1

            # ---------------------------------
            # ROUND STEP 2: trading phase
            # keep trading only within this round until no useful trade remains
            # ---------------------------------

            # print("--New trading round:")
            # for agent in agents:
            #     if not agent["completed"]:
            #         print("Agent {}".format(agent["agent_id"]))
            #         print("Album: {}".format(agent["album"]))
            #         print("Packets opened: {}".format(agent["packets"]))
            #         print("Stickers to exchange: {}".format(agent["stickers_to_exchange"]))
            

            traders = [agent for agent in agents if not agent["completed"]]

            for receiver in traders:
                if receiver["completed"]:
                    continue

                missing_stickers = list(all_stickers - receiver["album"])
                if not missing_stickers:
                    continue

                for donor in traders:
                    if donor["agent_id"] == receiver["agent_id"]:
                        continue
                    if donor["completed"]:
                        continue

                    for sticker in missing_stickers[:]:
                        if donor["stickers_to_exchange"].get(sticker, 0) > 0:
                            # donor gives one repeated sticker
                            donor["stickers_to_exchange"][sticker] -= 1
                            if donor["stickers_to_exchange"][sticker] == 0:
                                del donor["stickers_to_exchange"][sticker]

                            # receiver adds it to album
                            receiver["album"].add(sticker)
                            missing_stickers.remove(sticker)

                            # receiver may complete during trading
                            if len(receiver["album"]) == self.total_stickers:
                                receiver["completed"] = True
                                receiver["completion_rank"] = completion_rank
                                completion_rank += 1
                                break

            # after this point, we go back to the main while loop,
            # so incomplete agents open packets again

        results = sorted(
            agents,
            key=lambda agent: (
                float("inf") if agent["completion_rank"] is None else agent["completion_rank"]
            )
        )

        return results

if __name__ == "__main__":
    # simulation = MonteCarloTrading(total_stickers=980, stickers_in_pkg=7, n_iter=1000)
    # results = simulation.execute_one_agent()
    # stats = simulation.get_statistics(results)
    # simulation.plot_packets_distribution(results, "src/monte_carlo_world_cup_2026_album/static/monte_carlo_packet_dist.png")
    # results.to_csv("src/monte_carlo_world_cup_2026_album/static/monte_carlo_iterations_results.csv", index=False)
    # stats.to_csv("src/monte_carlo_world_cup_2026_album/static/monte_carlo_packet_dist_statistics.csv")

    # simulation = MonteCarloTrading(total_stickers=980, stickers_in_pkg=7, n_iter=10000)
    # results = simulation.execute_multiple_agents(n_agents=5)
    # results.to_csv(f"src/monte_carlo_world_cup_2026_album/static/monte_carlo_iterations_results_{results['agent'].nunique()}.csv", index=False)
    # for agent in results['agent'].unique():
    #     stats = simulation.get_statistics(results[results['agent']==agent])
    #     simulation.plot_packets_distribution(results[results['agent']==agent], f"src/monte_carlo_world_cup_2026_album/static/monte_carlo_packet_dist_multiple_{agent+1}.png")
    #     stats.to_csv(f"src/monte_carlo_world_cup_2026_album/static/monte_carlo_packet_dist_statistics_{agent+1}.csv")

    # simulation.boxplot_n_agents(results, "src/monte_carlo_world_cup_2026_album/static/monte_carlo_boxplot_n_agents.png")