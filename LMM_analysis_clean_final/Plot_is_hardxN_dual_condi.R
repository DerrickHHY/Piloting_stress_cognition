# Plot the simple slopes of the is_hard x N_dual_condi interaction.
# Final primary model: structure C, path_rmse, all seven stages.
# Run from github_pre/LMM_analysis_clean_final/ (or open its Rproj).
# Output: ../../is_hardxN_dual_condi.tiff

suppressPackageStartupMessages({
  library(dplyr)
  library(ggplot2)
  library(lme4)
  library(lmerTest)
})

# ---------------------------------------------------------------------------
# Data preparation (same cleaning and coding as Main_FT_Cog.Rmd)
# ---------------------------------------------------------------------------

df <- read.csv("Final_data/ft_data_long_cutting_distance.csv",
               stringsAsFactors = FALSE)
key_cols <- c("path_rmse", "jerk", "jerk_HP", "jerk_LP",
              "normalize_deviation", "alt_deviation")
abnormal_vals <- c(77777, 777778, 777779, 888, 777, 999)
abnormal_rows <- apply(df[key_cols], 1, function(row) any(row %in% abnormal_vals))
df_clean <- df[!abnormal_rows, ]

df_clean <- df_clean %>%
  filter(ID != "N20") %>%
  mutate(
    session_num = case_when(
      ID %in% c("N15", "N30", "N35") ~ NA_real_,
      action == "L1" ~ 1,
      action == "L2" ~ 2,
      action == "L3" ~ 3,
      action == "T1" ~ 4,
      action == "T2" ~ 5,
      TRUE ~ NA_real_
    )
  ) %>%
  mutate(
    session_num = case_when(
      ID == "N15" & action == "L2" ~ 1,
      ID == "N15" & action == "L3" ~ 2,
      ID == "N15" & action == "L4" ~ 3,
      ID == "N30" & action == "L2" ~ 1,
      ID == "N30" & action == "L3" ~ 2,
      ID == "N30" & action == "L4" ~ 3,
      ID == "N35" & action == "L2" ~ 1,
      ID == "N35" & action == "L3" ~ 2,
      ID == "N35" & action == "L5" ~ 3,
      action == "T1" ~ 4,
      action == "T2" ~ 5,
      TRUE ~ session_num
    )
  )

ids_na <- unique(df_clean$ID[is.na(df_clean$session_num)])
df_clean <- df_clean %>%
  mutate(
    session_num = case_when(
      !(ID %in% ids_na) ~ session_num,
      ID %in% ids_na & action == "L1" ~ 0,
      ID %in% ids_na & action == "L2" ~ 1,
      ID %in% ids_na & action == "L3" ~ 2,
      ID %in% ids_na & action == "L4" ~ 3,
      ID %in% ids_na & action == "L5" ~ 4,
      ID %in% ids_na & action == "L6" ~ 5,
      TRUE ~ session_num
    )
  )

flight_data <- df_clean
flight_data$is_hard <- ifelse(flight_data$action == "T2", 1, 0)
for (v in c("path_rmse", "jerk", "jerk_HP", "jerk_LP",
            "normalize_deviation", "alt_deviation")) {
  flight_data[[v]] <- log(flight_data[[v]])
}

all_stages <- c("WP0.5_WP1", "WP1_WP2", "WP2_WP3", "WP3_WP4",
                "WP4_WP5", "WP5_WP6", "WP6_WP6.5")

df_DB_re <- read.csv("RE_results/NBack_re.csv", stringsAsFactors = FALSE)
df_ST_re <- read.csv("RE_results/Stroop_re.csv", stringsAsFactors = FALSE)

dat_all <- flight_data %>%
  filter(stage %in% all_stages) %>%
  left_join(df_DB_re, by = "ID") %>%
  left_join(df_ST_re, by = "ID") %>%
  mutate(stage = factor(stage, levels = all_stages))

# ---------------------------------------------------------------------------
# Fit the final primary path_rmse model (structure C, all four cognitive
# predictors, all seven stages)
# ---------------------------------------------------------------------------

path_formula <- paste(
  c("session_num + is_hard * stage",
    "is_hard * N_Block", "is_hard * N_dual_condi",
    "is_hard * N_sing_condi", "is_hard * S_condi",
    "stage * N_Block", "stage * N_dual_condi",
    "stage * N_sing_condi", "stage * S_condi",
    "(1 + session_num + is_hard + stage | ID)"),
  collapse = " + "
)

model <- lmer(
  as.formula(paste("path_rmse ~", path_formula)),
  data = dat_all,
  REML = TRUE,
  control = lmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))
)

# ---------------------------------------------------------------------------
# Predicted simple slopes at the 10th, 50th, and 90th percentiles of
# N_dual_condi, at the reference stage and mean session/other cognitive slopes
# ---------------------------------------------------------------------------

n_dual_q <- quantile(dat_all$N_dual_condi, probs = c(.10, .50, .90), na.rm = TRUE)
q_labels <- c("10th percentile", "50th percentile", "90th percentile")

newdat <- expand.grid(
  is_hard = c(0, 1),
  percentile = factor(q_labels, levels = q_labels),
  stringsAsFactors = FALSE
)
newdat$N_dual_condi <- unname(n_dual_q[as.integer(newdat$percentile)])
newdat$session_num <- mean(dat_all$session_num, na.rm = TRUE)
newdat$N_Block <- mean(dat_all$N_Block, na.rm = TRUE)
newdat$N_sing_condi <- mean(dat_all$N_sing_condi, na.rm = TRUE)
newdat$S_condi <- mean(dat_all$S_condi, na.rm = TRUE)
newdat$stage <- factor(all_stages[1], levels = all_stages)
newdat$ID <- dat_all$ID[1]

pred <- predict(model, newdata = newdat, re.form = NA, se.fit = TRUE)
newdat$fit <- pred$fit
newdat$se <- pred$se.fit
newdat$lower <- newdat$fit - 1.96 * newdat$se
newdat$upper <- newdat$fit + 1.96 * newdat$se

# ---------------------------------------------------------------------------
# Plot
# ---------------------------------------------------------------------------

cols <- c(
  "10th percentile" = "#0072B2",
  "50th percentile" = "#009E73",
  "90th percentile" = "#D55E00"
)
linetypes <- c(
  "10th percentile" = "dotted",
  "50th percentile" = "dashed",
  "90th percentile" = "solid"
)

p <- ggplot(newdat, aes(x = is_hard, y = fit,
                        colour = percentile, linetype = percentile,
                        group = percentile)) +
  geom_ribbon(aes(ymin = lower, ymax = upper, fill = percentile),
              alpha = 0.15, colour = NA) +
  geom_line(linewidth = 0.8) +
  scale_x_continuous(
    breaks = c(0, 1),
    labels = c("0 (non-T2)", "1 (T2)"),
    expand = expansion(mult = c(0.04, 0.04))
  ) +
  scale_colour_manual(values = cols, name = "N_dual_condi") +
  scale_linetype_manual(values = linetypes, name = "N_dual_condi") +
  scale_fill_manual(values = cols, guide = "none") +
  labs(
    x = "Perturbation condition (is_hard)",
    y = "Predicted log(path_rmse)"
  ) +
  theme_bw(base_size = 12) +
  theme(
    panel.grid.minor = element_blank(),
    legend.position = "right",
    legend.title = element_text(face = "bold"),
    plot.margin = margin(8, 8, 8, 8)
  )

out_tiff <- file.path("..", "..", "is_hardxN_dual_condi.tiff")
ggsave(
  filename = out_tiff,
  plot = p,
  device = "tiff",
  width = 5,
  height = 4,
  units = "in",
  dpi = 300,
  compression = "lzw"
)
cat("Saved:", normalizePath(out_tiff), "\n")
