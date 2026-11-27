***---ReadMe Description Oct 25, 2026---***
This program was built to test a variety of different trading bots on the actual stock market.
Some of these bots use traditional trading strategies, some linear regression, some learning networks.
Since this has been built to be able to run many bots simultaneously, different bots may be added later.  Currently there are 9 models.
The program saves its trading predictions and the bot rankings over time so that these can be compared.
These files are saved in \Saved_Dictionaries\ and are saved with the current date
This program uses Alpacas UI to get its trading data and make the trades.
The main function to be run is BotManager.py which handles the running of each different model.
The program will be first run on Oct 26 2026, and is currently configured to be manually run every ~2 weeks.
Each time the program is run the models will make trades up to 75% of their current cash.
Sell functionality is determined by model, but generally is when the predicted returns are less than the current returns or loss > 2%.
If you have any questions, please feel free to reach out at 789william@hotmail.ca, and thank you for taking the time to read through my project

Thanks, William 
Oct 25, 2026
***---ReadMe Description Oct 25, 2026---***


---Change Log Nov 27, 2026---
I have finished the GUI and added the screenshots of the pages and the markups to a folder for visuals in the GitHub
The GUI consists of two main pages; the Bot Info page and the Bot Actions page
The Bot Info page displays the overall rankings of the bots and their equity, and the individual positions of each bot
The Bot Actions page allows the user to buy or sell stocks, and to run the program for auto buy and sell of stocks
In both pages, the selected bot can be changed using a horizontal carousal at the bottom of the page
Note: You cannot buy or sell stocks for the Trad model due to its unique requirements
In order to have up-to-date information on the pages, I had to add the dictionary population to the start of the pages
This slows down page changing significantly, but is necessary (will maybe look into ways of speeding this up later)
I put the Main loop into a function so that this can be run from the GUI, however this does not change functionality
I will maybe look later at the GUI for improvements on load speeds or adding extra functionality, but am happy for now
I will continue to run the bots, and next steps will likely include working more on adding bots with improved function

Thanks, William
Nov 27, 2026


---Change Log Nov 23, 2026---
I have run the program for a third time and got an error when creating the SELL request error dictionary
I used the wrong Dict (used current_positions instead of predictions) to generate the error dictionary, which has now been fixed
I also saw that I was running the BUY orders before the SELL orders
The BUY orders should be able to use the money from the SELL's (whole point of separating these into different functions), so I changed the order
When I ran the program again after the error, I allowed another round of BUY's so that the SELL money could be used
**Will maybe need to look into checking for existing BUY/SELL orders before submitting a new SELL/BUY order (original error, added to TODOS)
Also...
I have started work on the GUI for the bot so that this can be ran in a more accessible manner
The data display page is complete, but I am hoping to have the rest done in a few days, will likely make another entry soon.

Thanks, William
Nov 23, 2026


---Change Log Nov 09, 2026---
I have run the program for the second time and fixed a variety of issues that came up
These are the larger ones below:
    -Fixed an issue with selling stocks that was not caught due to dictionary referencing
    -Fixed an issue with saving failed requests due to the error handling in functions
    -Fixed Trad stocks accidentally being able to sell stock
    -Fixed saving of the rankings dictionary
    -Manually remade some BUY requests and removed SDNK due to no longer available
One thing to note is due to the delay between buying and selling stocks the models would only buy with the money before stocks were sold
In order to change this to use money from newly sold stocks, I have split the BUYSELL function into 2; a BUY and a SELL
This is to add enough delay for the SELL requests to be in effect
Due to this I have rerun the BUY requests for the models so that the cash was not so high

Thanks, William
Nov 9, 2026


---Change Log Nov 03, 2026---
I have reconfigured the BotManager to be function based now (split into BotManagerFunctions and MainBotManager) to be more readable and usable
The functionality remains the same, just split into functions
One major difference of note is that the Trad functions have been moved into the loops now and Trad has been added to the models
Another is that all stock candles are downloaded and saved at the beginning of the program instead of individually as that ticker is predicted
Many small ease of use and QOL changes have been made for readability of the log
A new model has been added called LrgLSTM
This is an LSTM model that is trained over all stocks and times 
The model is similar to MultLSTM, however the actual model is larger due to the much larger data set it works with
Both LSTM models will now be saving their model weights now to allow for faster running of the program
The LrgLSTM has already been trained and model saved, however it will start when I run the full program again on the two week mark 
    ->(IT WILL BE TWO WEEKS BEHIND THE OTHER MODELS)
BotManager.py has been renamed to BotManager_Retired.py

Thanks, William
Nov 3, 2026






